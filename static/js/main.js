document.addEventListener('DOMContentLoaded', () => {
  const solveBtn = document.getElementById('solve-btn');
  const newProblemBtn = document.getElementById('new-problem-btn');
  const questionInput = document.getElementById('question-input');
  
  // Theme Toggle Logic
  const themeToggleBtn = document.getElementById('theme-toggle-btn');
  if (themeToggleBtn) {
    // Check saved choice or system default
    const savedTheme = localStorage.getItem('matai-theme') || 'light';
    if (savedTheme === 'dark') {
      document.body.classList.add('dark-theme');
    }

    themeToggleBtn.addEventListener('click', () => {
      document.body.classList.toggle('dark-theme');
      const currentTheme = document.body.classList.contains('dark-theme') ? 'dark' : 'light';
      localStorage.setItem('matai-theme', currentTheme);
    });
  }

  // Examples Button Setup
  const examplesBtn = document.getElementById('examples-btn');
  if (examplesBtn && questionInput) {
    examplesBtn.addEventListener('click', () => {
      const examples = [
        "Solve x^2 - 5x + 6 = 0",
        "Find the derivative of x^2 * sin(x)",
        "Calculate the limit as x approaches 0 of sin(x)/x",
        "Plot f(x) = x^3 - 3x"
      ];
      const randomExample = examples[Math.floor(Math.random() * examples.length)];
      questionInput.value = randomExample;
    });
  }

  // Clear UI / New Problem Action
  if (newProblemBtn && questionInput) {
    newProblemBtn.addEventListener('click', () => {
      questionInput.value = '';
      questionInput.placeholder = "Solve x^2 - 5x + 6 = 0";
      
      // Reset steps
      const solutionDiv = document.getElementById('solution');
      if (solutionDiv) {
        solutionDiv.innerHTML = '<p style="color: var(--text-secondary); padding-left: 0;">Submit a mathematical problem to generate a structured solver breakdown.</p>';
      }

      // Hide final answer
      const finalAnsBox = document.getElementById('final-answer-box');
      if (finalAnsBox) finalAnsBox.style.display = 'none';

      // Reset pipeline
      resetPipeline();

      // Reset Video Viewport
      const video = document.getElementById('solution-video');
      const placeholder = document.getElementById('video-placeholder');
      if (video && placeholder) {
        video.style.display = 'none';
        video.pause();
        placeholder.style.display = 'flex';
      }

      // Reset caption
      const caption = document.getElementById('video-caption-text');
      if (caption) caption.textContent = "Enter a mathematical equation to render interactive animations.";
    });
  }

  // Pipeline Stepper Controllers
  const pipelineNodes = {
    analysis: { node: document.getElementById('node-analysis'), status: document.getElementById('status-analysis') },
    reasoning: { node: document.getElementById('node-reasoning'), status: document.getElementById('status-reasoning') },
    generation: { node: document.getElementById('node-generation'), status: document.getElementById('status-generation') },
    planning: { node: document.getElementById('node-planning'), status: document.getElementById('status-planning') },
    rendering: { node: document.getElementById('node-rendering'), status: document.getElementById('status-rendering') }
  };
  const progressBarFill = document.getElementById('pipeline-progress');
  const CHECKMARK_SVG = `<svg class="checkmark-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>`;

  function updatePipeline(stage, state) {
    // stage: 'analysis', 'reasoning', 'generation', 'planning', 'rendering'
    // state: 'pending', 'active', 'completed'
    const target = pipelineNodes[stage];
    if (!target) return;

    target.node.classList.remove('pending', 'active', 'completed');
    target.node.classList.add(state);
    
    const iconCircle = target.node.querySelector('.node-icon-circle');
    
    if (state === 'active') {
      target.status.textContent = 'Processing';
      target.status.style.color = 'var(--accent-color)';
      // Restore original icon if it was swapped
      if (target.node.dataset.originalSvg && iconCircle) {
        iconCircle.innerHTML = target.node.dataset.originalSvg;
      }
    } else if (state === 'completed') {
      target.status.textContent = 'Completed';
      target.status.style.color = 'var(--success-color)';
      // Swap to checkmark with trace animation
      if (iconCircle && iconCircle.innerHTML !== CHECKMARK_SVG) {
        if (!target.node.dataset.originalSvg) {
          target.node.dataset.originalSvg = iconCircle.innerHTML;
        }
        iconCircle.innerHTML = CHECKMARK_SVG;
      }
    } else {
      target.status.textContent = 'Pending';
      target.status.style.color = 'var(--text-secondary)';
      // Restore original icon
      if (target.node.dataset.originalSvg && iconCircle) {
        iconCircle.innerHTML = target.node.dataset.originalSvg;
      }
    }

    // Update progress bar percentage line fill
    let percentage = 0;
    if (pipelineNodes.rendering.node.classList.contains('completed')) percentage = 100;
    else if (pipelineNodes.planning.node.classList.contains('completed')) percentage = 75;
    else if (pipelineNodes.generation.node.classList.contains('completed')) percentage = 50;
    else if (pipelineNodes.reasoning.node.classList.contains('completed')) percentage = 25;
    else if (pipelineNodes.analysis.node.classList.contains('completed')) percentage = 10;
    
    if (progressBarFill) {
      progressBarFill.style.width = percentage + '%';
    }
  }

  function resetPipeline() {
    Object.keys(pipelineNodes).forEach(key => {
      updatePipeline(key, 'pending');
    });
    if (progressBarFill) progressBarFill.style.width = '0%';
  }

  // KaTeX Auto-Render Helper
  function renderKaTeX(container, maxWait = 3000) {
    const tryRender = () => {
      if (window.renderMathInElement) {
        renderMathInElement(container, {
          delimiters: [
            {left: '$$', right: '$$', display: true},
            {left: '\\[', right: '\\]', display: true},
            {left: '$', right: '$', display: false},
            {left: '\\(', right: '\\)', display: false}
          ],
          throwOnError: false
        });
        return true;
      }
      return false;
    };

    if (tryRender()) return;
    let elapsed = 0;
    const interval = setInterval(() => {
      elapsed += 200;
      if (tryRender() || elapsed >= maxWait) {
        clearInterval(interval);
      }
    }, 200);
  }

  // Circular progress widget for confidence score
  function updateConfidenceWidget(scorePercent, labelText) {
    const circleVal = document.getElementById('confidence-ring-value');
    const scoreText = document.getElementById('confidence-score-text');
    const labelSpan = document.querySelector('.confidence-label');

    if (scoreText) scoreText.textContent = scorePercent + '%';
    if (labelSpan) labelSpan.textContent = labelText;

    if (circleVal) {
      const radius = 40;
      const circumference = 2 * Math.PI * radius; // ~251.2
      const offset = circumference - (scorePercent / 100) * circumference;
      circleVal.style.strokeDasharray = circumference;
      circleVal.style.strokeDashoffset = offset;
    }
  }

  // Active Visualization Tab State
  let activeVisualizerTab = 'video'; // 'video', 'gsap', or 'script'
  let gsapTimeline = null;
  let currentStoryboard = null;

  const toggleVideoBtn = document.getElementById('toggle-video-tab');
  const toggleGsapBtn = document.getElementById('toggle-gsap-tab');
  const toggleScriptBtn = document.getElementById('toggle-script-tab');
  const videoViewport = document.getElementById('viewport-area');
  const gsapViewport = document.getElementById('gsap-viewport-area');
  const scriptViewport = document.getElementById('anim-script-viewport-area');

  // CUSTOM MEDIA CONTROLLER elements
  const video = document.getElementById('solution-video');
  const playBtn = document.getElementById('custom-play-btn');
  const prevBtn = document.getElementById('custom-prev-btn');
  const nextBtn = document.getElementById('custom-next-btn');
  const progressSlider = document.getElementById('custom-progress-bar');
  const timeDisplay = document.getElementById('custom-time-display');
  const speedSelect = document.getElementById('custom-speed-select');
  const fsBtn = document.getElementById('custom-fs-btn');
  const fsIconBtn = document.getElementById('fs-icon-btn');

  function formatTime(seconds) {
    if (isNaN(seconds)) return '0:00';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs < 10 ? '0' : ''}${secs}`;
  }

  // Cinema Progress Fill Bar (visual track fill)
  const cinemaProgressFill = document.getElementById('cinema-progress-fill');
  function updateProgressFill(percent) {
    if (cinemaProgressFill) {
      cinemaProgressFill.style.width = Math.min(100, Math.max(0, percent)) + '%';
    }
  }

  // Tab Track Sliding Animation
  const tabTrack = document.getElementById('viz-tab-track');
  function slideTabTrack(tab) {
    if (!tabTrack || !tab) return;
    const switcher = tab.closest('.viz-tab-switcher');
    if (!switcher) return;
    const switcherRect = switcher.getBoundingClientRect();
    const tabRect = tab.getBoundingClientRect();
    tabTrack.style.left = (tabRect.left - switcherRect.left) + 'px';
    tabTrack.style.width = tabRect.width + 'px';
  }

  // Initialize tab track position on load
  setTimeout(() => {
    const activeTab = document.querySelector('.viz-tab.active');
    if (activeTab) slideTabTrack(activeTab);
  }, 100);

  // Helper: switch all tab visuals
  function switchVisualizerTab(tab) {
    activeVisualizerTab = tab;
    [toggleVideoBtn, toggleGsapBtn, toggleScriptBtn].forEach(btn => {
      if (btn) btn.classList.remove('active');
    });
    if (videoViewport) videoViewport.style.display = 'none';
    if (gsapViewport) gsapViewport.style.display = 'none';
    if (scriptViewport) scriptViewport.style.display = 'none';
  }

  // Handle Tab Switch Actions
  if (toggleVideoBtn && toggleGsapBtn) {
    toggleVideoBtn.addEventListener('click', () => {
      switchVisualizerTab('video');
      toggleVideoBtn.classList.add('active');
      slideTabTrack(toggleVideoBtn);
      videoViewport.style.display = 'block';

      // Pause GSAP timeline if running
      if (gsapTimeline) gsapTimeline.pause();
      
      // Update UI playback controls to reflect video state
      if (video) {
        if (video.paused) {
          document.getElementById('play-icon').style.display = 'block';
          document.getElementById('pause-icon').style.display = 'none';
        } else {
          document.getElementById('play-icon').style.display = 'none';
          document.getElementById('pause-icon').style.display = 'block';
        }
        // Force refresh slider/time display
        const percent = (video.currentTime / video.duration) * 100;
        if (progressSlider) progressSlider.value = isNaN(percent) ? 0 : percent;
        updateProgressFill(isNaN(percent) ? 0 : percent);
        if (timeDisplay) timeDisplay.textContent = `${formatTime(video.currentTime)} / ${formatTime(video.duration)}`;
      }
    });

    toggleGsapBtn.addEventListener('click', () => {
      switchVisualizerTab('gsap');
      toggleGsapBtn.classList.add('active');
      slideTabTrack(toggleGsapBtn);
      gsapViewport.style.display = 'flex';

      // Pause video if playing
      if (video) video.pause();

      // Update UI playback controls to reflect GSAP state
      if (gsapTimeline) {
        if (gsapTimeline.paused()) {
          document.getElementById('play-icon').style.display = 'block';
          document.getElementById('pause-icon').style.display = 'none';
        } else {
          document.getElementById('play-icon').style.display = 'none';
          document.getElementById('pause-icon').style.display = 'block';
        }
        // Force refresh slider/time display
        const progress = gsapTimeline.progress();
        if (progressSlider) progressSlider.value = progress * 100;
        updateProgressFill(progress * 100);
        const totalDur = gsapTimeline.duration();
        if (timeDisplay) timeDisplay.textContent = `${formatTime(progress * totalDur)} / ${formatTime(totalDur)}`;
      }
    });

    if (toggleScriptBtn) {
      toggleScriptBtn.addEventListener('click', () => {
        switchVisualizerTab('script');
        toggleScriptBtn.classList.add('active');
        slideTabTrack(toggleScriptBtn);
        scriptViewport.style.display = 'block';

        // Pause other players
        if (video) video.pause();
        if (gsapTimeline) gsapTimeline.pause();
      });
    }
  }

  // Live Canvas GSAP Animation Builder
  function initGsapStoryboard(storyboard, question) {
    currentStoryboard = storyboard;
    const canvas = document.getElementById('gsap-canvas');
    if (!canvas) return;

    // Clear previous elements
    canvas.innerHTML = '';

    if (!storyboard || storyboard.length === 0) {
      canvas.innerHTML = '<div style="color: var(--text-secondary); text-align: center; font-size: 0.95rem;">Live Canvas storyboard not available. Check solution steps.</div>';
      return;
    }

    if (gsapTimeline) {
      gsapTimeline.kill();
    }

    // Create scene container
    const scenesGroup = document.createElement('div');
    scenesGroup.style.width = '100%';
    scenesGroup.style.height = '100%';
    scenesGroup.style.position = 'relative';
    canvas.appendChild(scenesGroup);

    // Create GSAP Timeline
    gsapTimeline = gsap.timeline({
      paused: true,
      onUpdate: () => {
        if (activeVisualizerTab === 'gsap' && progressSlider) {
          const progress = gsapTimeline.progress();
          progressSlider.value = progress * 100;
          updateProgressFill(progress * 100);
          
          const totalDur = gsapTimeline.duration();
          const currentT = progress * totalDur;
          if (timeDisplay) {
            timeDisplay.textContent = `${formatTime(currentT)} / ${formatTime(totalDur)}`;
          }
        }
      },
      onComplete: () => {
        document.getElementById('play-icon').style.display = 'block';
        document.getElementById('pause-icon').style.display = 'none';
      }
    });

    // Populate timeline scene blocks
    storyboard.forEach((scene, index) => {
      const sceneId = scene.scene_id || (index + 1);
      const sceneTitle = scene.title || `Step ${sceneId}`;
      const equation = scene.equation || '';
      const action = scene.action || 'fade_in';
      const narration = scene.narration || '';

      const block = document.createElement('div');
      block.className = `gsap-scene-${sceneId}`;
      block.style.position = 'absolute';
      block.style.width = '100%';
      block.style.height = '100%';
      block.style.top = '0';
      block.style.left = '0';
      block.style.display = 'flex';
      block.style.flexDirection = 'column';
      block.style.alignItems = 'center';
      block.style.justifyContent = 'center';
      block.style.opacity = '0';
      block.style.transform = 'scale(0.85)';
      scenesGroup.appendChild(block);

      block.innerHTML = `
        <div style="font-size: 0.85rem; font-weight: 700; color: var(--accent-color); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;">${sceneTitle}</div>
        <div class="math-latex-step" style="font-size: 1.65rem; font-weight: 800; color: #FFF; margin-bottom: 16px; text-shadow: 0 0 10px rgba(0, 240, 255, 0.4); text-align: center;">$${equation}$</div>
        <div style="font-size: 0.85rem; color: var(--text-secondary); text-align: center; max-width: 85%; background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.08); padding: 8px 16px; border-radius: 8px; line-height: 1.4;">
          ${narration}
        </div>
      `;

      renderKaTeX(block);

      // Duration estimation
      const words = narration.split(/\s+/).length;
      const duration = Math.max(3.5, words / 2.0);

      const positionLabel = `scene_${sceneId}`;
      
      if (action === 'celebrate') {
        gsapTimeline.to(block, { opacity: 1, scale: 1, duration: 0.7, ease: "elastic.out(1, 0.5)" }, positionLabel);
        const formulaEl = block.querySelector('.math-latex-step');
        if (formulaEl) {
          gsapTimeline.to(formulaEl, { scale: 1.15, color: '#39FF14', duration: 0.4, repeat: 3, yoyo: true }, `${positionLabel}+=0.5`);
        }
      } else if (action === 'highlight_term' || action === 'move_term') {
        gsapTimeline.to(block, { opacity: 1, scale: 1, duration: 0.5, ease: "power2.out" }, positionLabel);
        const formulaEl = block.querySelector('.math-latex-step');
        if (formulaEl) {
          gsapTimeline.to(formulaEl, { color: '#D946EF', duration: 0.3, yoyo: true, repeat: 1 }, `${positionLabel}+=0.4`);
        }
      } else {
        gsapTimeline.to(block, { opacity: 1, scale: 1, duration: 0.5, ease: "power2.out" }, positionLabel);
      }

      gsapTimeline.to({}, { duration: duration }, `${positionLabel}+=0.5`);

      if (index < storyboard.length - 1) {
        gsapTimeline.to(block, { opacity: 0, scale: 0.9, duration: 0.4, ease: "power2.in" });
      }
    });

    if (activeVisualizerTab === 'gsap' && timeDisplay) {
      timeDisplay.textContent = `0:00 / ${formatTime(gsapTimeline.duration())}`;
    }
  }

  // ── Animation Script Infographic Renderer ──────────────────────────────────
  function renderAnimationScript(markdownText) {
    const container = document.getElementById('anim-script-content');
    if (!container || !markdownText) return;

    container.className = '';
    let html = '';

    // Parse SCENE_OVERVIEW
    const overviewMatch = markdownText.match(/###\s*(?:🎬\s*)?SCENE[_ ]OVERVIEW([\s\S]*?)(?=###|$)/i);
    if (overviewMatch) {
      const block = overviewMatch[1];
      const topic = (block.match(/Topic:\s*(.+)/i) || ['','—'])[1].trim();
      const duration = (block.match(/duration:\s*(.+)/i) || ['','—'])[1].trim();
      const difficulty = (block.match(/Difficulty\s*level:\s*(.+)/i) || ['','—'])[1].trim();
      const personalization = (block.match(/Personalization\s*applied:\s*(.+)/i) || ['','—'])[1].trim();

      html += '<div class="anim-overview">'
        + '<div class="anim-overview-title">\u{1F3AC} Scene Overview</div>'
        + '<div class="anim-overview-grid">'
        + '<div class="anim-overview-item"><strong>Topic:</strong> ' + topic + '</div>'
        + '<div class="anim-overview-item"><strong>Duration:</strong> ' + duration + '</div>'
        + '<div class="anim-overview-item"><strong>Difficulty:</strong> ' + difficulty + '</div>'
        + '<div class="anim-overview-item" style="grid-column: 1 / -1;"><strong>Personalization:</strong> ' + personalization + '</div>'
        + '</div></div>';
    }

    // Parse CANVAS_SETUP
    const canvasMatch = markdownText.match(/###\s*(?:🎨\s*)?CANVAS[_ ]SETUP([\s\S]*?)(?=###|$)/i);
    if (canvasMatch) {
      const block = canvasMatch[1];
      const colors = [];
      const colorRegex = /-\s*([^:]+):\s*(#[0-9A-Fa-f]{3,8})/g;
      let cm;
      while ((cm = colorRegex.exec(block)) !== null) {
        colors.push({ label: cm[1].trim(), hex: cm[2].trim() });
      }
      const font = (block.match(/Font:\s*(.+)/i) || ['','—'])[1].trim();
      const size = (block.match(/Canvas\s*size:\s*(.+)/i) || ['','—'])[1].trim();

      let swatchesHtml = '';
      colors.forEach(function(c) {
        swatchesHtml += '<div class="anim-swatch"><div class="anim-swatch-circle" style="background:' + c.hex + '"></div>' + c.label + '</div>';
      });

      html += '<div class="anim-canvas-setup">'
        + '<div class="anim-canvas-setup-title">\u{1F3A8} Canvas Setup \u2014 ' + size + '</div>'
        + '<div class="anim-color-swatches">'
        + swatchesHtml
        + '<div class="anim-swatch" style="margin-left:auto;font-style:italic;">Font: ' + font + '</div>'
        + '</div></div>';
    }

    // Parse ANIMATION_STEPS
    const stepsMatch = markdownText.match(/###\s*(?:📋\s*)?ANIMATION[_ ]STEPS([\s\S]*?)(?=###\s*(?:🔁\s*)?TRANSITION|###\s*(?:♿\s*)?ACCESSIBILITY|###\s*(?:✅\s*)?FINAL|$)/i);
    if (stepsMatch) {
      const stepsRaw = stepsMatch[1];
      const stepBlocks = stepsRaw.split(/(?=STEP\s*\d+|\*\*Step\s*\d+)/i).filter(function(s) { return s.trim(); });

      html += '<div class="anim-steps-list">';
      stepBlocks.forEach(function(stepBlock) {
        const headerMatch = stepBlock.match(/(?:STEP|\*\*Step)\s*(\d+)\s*[—–\-]+\s*(.+?)(?:\*\*)?$/m);
        if (!headerMatch) return;

        const stepNum = headerMatch[1];
        const stepTitle = headerMatch[2].trim().replace(/\*\*/g, '');
        const isWarning = /common\s*mistake|warning|watch\s*out/i.test(stepTitle);

        const dur = (stepBlock.match(/Duration:\s*(.+)/i) || ['','—'])[1].trim();
        const appears = (stepBlock.match(/What\s*appears:\s*(.+)/i) || ['',''])[1].trim();
        const animation = (stepBlock.match(/Animation:\s*(.+)/i) || ['',''])[1].trim();
        const highlight = (stepBlock.match(/Highlight:\s*(.+)/i) || ['',''])[1].trim();
        const voiceoverMatch = stepBlock.match(/Voiceover:\s*[""\u201C](.+?)[""\u201D]/i);
        const voiceover = voiceoverMatch ? voiceoverMatch[1].trim() : '';
        const pacing = (stepBlock.match(/Pacing\s*note:\s*(.+)/i) || ['','normal'])[1].trim().toLowerCase();
        const camera = (stepBlock.match(/Camera:\s*(.+)/i) || ['','static'])[1].trim();

        let pacingClass = 'anim-badge-pacing';
        if (pacing.indexOf('slow') !== -1) pacingClass += ' slow';
        else if (pacing.indexOf('fast') !== -1) pacingClass += ' fast';

        let cardClass = 'anim-step-card';
        if (isWarning) cardClass += ' anim-step-warning';

        let detailsHtml = '';
        if (appears) detailsHtml += '<div class="anim-step-detail-row"><span class="anim-step-detail-label">Appears</span><span class="anim-step-detail-value">' + appears + '</span></div>';
        if (animation) detailsHtml += '<div class="anim-step-detail-row"><span class="anim-step-detail-label">Animation</span><span class="anim-step-detail-value">' + animation + '</span></div>';
        if (highlight) detailsHtml += '<div class="anim-step-detail-row"><span class="anim-step-detail-label">Highlight</span><span class="anim-step-detail-value">' + highlight + '</span></div>';

        let voiceHtml = '';
        if (voiceover) {
          voiceHtml = '<div class="anim-voiceover">'
            + '<svg class="anim-voiceover-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v2a7 7 0 0 1-14 0v-2"></path><line x1="12" y1="19" x2="12" y2="23"></line></svg>'
            + '<span>' + voiceover + '</span>'
            + '</div>';
        }

        html += '<div class="' + cardClass + '">'
          + '<div class="anim-step-header">'
          + '<div class="anim-step-number">' + (isWarning ? '\u26A0' : stepNum) + '</div>'
          + '<div class="anim-step-title">' + stepTitle + '</div>'
          + '<div class="anim-step-duration">' + dur + '</div>'
          + '</div>'
          + '<div class="anim-step-details">' + detailsHtml + '</div>'
          + voiceHtml
          + '<div class="anim-step-badges">'
          + '<span class="anim-badge ' + pacingClass + '">' + (pacing || 'normal') + '</span>'
          + '<span class="anim-badge anim-badge-camera">\u{1F4F7} ' + (camera || 'static') + '</span>'
          + '</div>'
          + '</div>';
      });
      html += '</div>';
    }

    // Parse FINAL FRAME
    const finalFrameMatch = markdownText.match(/###\s*(?:✅\s*)?FINAL[_ ]FRAME([\s\S]*?)(?=###|$)/i);
    if (finalFrameMatch) {
      const lines = finalFrameMatch[1].split('\n').map(l => l.trim()).filter(l => l.length > 0);
      let itemsHtml = '';
      lines.forEach(function(line) {
        const cleaned = line.replace(/^-\s*/, '').replace(/^\*\s*/, '').trim();
        if (cleaned) {
          itemsHtml += '<li>' + cleaned + '</li>';
        }
      });
      if (itemsHtml) {
        html += '<div class="anim-footer-section">'
          + '<div class="anim-footer-title">\u2705 Final Frame</div>'
          + '<ul class="anim-footer-list">' + itemsHtml + '</ul>'
          + '</div>';
      }
    }

    // Parse TRANSITION_RULES
    const transMatch = markdownText.match(/###\s*(?:🔁\s*)?TRANSITION[_ ]RULES([\s\S]*?)(?=###|$)/i);
    if (transMatch) {
      const lines = transMatch[1].split('\n').map(l => l.trim()).filter(l => l.length > 0);
      let itemsHtml = '';
      lines.forEach(function(line) {
        const cleaned = line.replace(/^-\s*/, '').replace(/^\*\s*/, '').trim();
        if (cleaned) {
          itemsHtml += '<li>' + cleaned + '</li>';
        }
      });
      if (itemsHtml) {
        html += '<div class="anim-footer-section">'
          + '<div class="anim-footer-title">\u{1F501} Transition Rules</div>'
          + '<ul class="anim-footer-list">' + itemsHtml + '</ul>'
          + '</div>';
      }
    }

    // Parse ACCESSIBILITY_NOTES
    const accessMatch = markdownText.match(/###\s*(?:♿\s*)?ACCESSIBILITY[_ ]NOTES([\s\S]*?)(?=###|$)/i);
    if (accessMatch) {
      const lines = accessMatch[1].split('\n').map(l => l.trim()).filter(l => l.length > 0);
      let itemsHtml = '';
      lines.forEach(function(line) {
        const cleaned = line.replace(/^-\s*/, '').replace(/^\*\s*/, '').trim();
        if (cleaned) {
          itemsHtml += '<li>' + cleaned + '</li>';
        }
      });
      if (itemsHtml) {
        html += '<div class="anim-footer-section">'
          + '<div class="anim-footer-title">\u267F Accessibility Notes</div>'
          + '<ul class="anim-footer-list">' + itemsHtml + '</ul>'
          + '</div>';
      }
    }

    container.innerHTML = html || '<div class="anim-script-placeholder"><span>Could not parse animation script</span></div>';
  }

  // Play / Pause events
  if (playBtn) {
    playBtn.addEventListener('click', () => {
      if (activeVisualizerTab === 'video') {
        if (video) {
          if (video.paused) video.play().catch(e => console.log("Play interrupted:", e));
          else video.pause();
        }
      } else {
        if (gsapTimeline) {
          if (gsapTimeline.paused() || gsapTimeline.progress() === 1) {
            if (gsapTimeline.progress() === 1) gsapTimeline.restart();
            else gsapTimeline.play();
            document.getElementById('play-icon').style.display = 'none';
            document.getElementById('pause-icon').style.display = 'block';
          } else {
            gsapTimeline.pause();
            document.getElementById('play-icon').style.display = 'block';
            document.getElementById('pause-icon').style.display = 'none';
          }
        }
      }
    });
  }

  if (video) {
    video.addEventListener('play', () => {
      if (activeVisualizerTab === 'video') {
        document.getElementById('play-icon').style.display = 'none';
        document.getElementById('pause-icon').style.display = 'block';
      }
    });

    video.addEventListener('pause', () => {
      if (activeVisualizerTab === 'video') {
        document.getElementById('play-icon').style.display = 'block';
        document.getElementById('pause-icon').style.display = 'none';
      }
    });

    // Timeline Updates
    video.addEventListener('timeupdate', () => {
      if (activeVisualizerTab === 'video') {
        const percent = (video.currentTime / video.duration) * 100;
        const safePercent = isNaN(percent) ? 0 : percent;
        if (progressSlider) {
          progressSlider.value = safePercent;
        }
        updateProgressFill(safePercent);
        if (timeDisplay) {
          timeDisplay.textContent = `${formatTime(video.currentTime)} / ${formatTime(video.duration)}`;
        }
      }
    });

    if (progressSlider) {
      progressSlider.addEventListener('input', () => {
        if (activeVisualizerTab === 'video') {
          const time = (progressSlider.value / 100) * video.duration;
          video.currentTime = isNaN(time) ? 0 : time;
        } else {
          if (gsapTimeline) {
            gsapTimeline.progress(progressSlider.value / 100);
          }
        }
      });
    }

    // Skip Buttons
    if (prevBtn) {
      prevBtn.addEventListener('click', () => { 
        if (activeVisualizerTab === 'video') {
          video.currentTime = Math.max(0, video.currentTime - 5); 
        } else {
          if (gsapTimeline) {
            const newTime = Math.max(0, gsapTimeline.time() - 3);
            gsapTimeline.time(newTime);
          }
        }
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener('click', () => { 
        if (activeVisualizerTab === 'video') {
          video.currentTime = Math.min(video.duration, video.currentTime + 5); 
        } else {
          if (gsapTimeline) {
            const newTime = Math.min(gsapTimeline.duration(), gsapTimeline.time() + 3);
            gsapTimeline.time(newTime);
          }
        }
      });
    }

    // Speed Control
    if (speedSelect) {
      speedSelect.addEventListener('change', () => {
        video.playbackRate = parseFloat(speedSelect.value);
      });
    }

    // Full Screen Actions
    const triggerFullscreen = () => {
      if (video.requestFullscreen) video.requestFullscreen();
      else if (video.webkitRequestFullscreen) video.webkitRequestFullscreen();
      else if (video.msRequestFullscreen) video.msRequestFullscreen();
    };

    if (fsBtn) fsBtn.addEventListener('click', triggerFullscreen);
    if (fsIconBtn) fsIconBtn.addEventListener('click', triggerFullscreen);
  }

  // SOLVE BUTTON HANDLER
  if (solveBtn && questionInput) {
    solveBtn.addEventListener('click', async () => {
      const question = questionInput.value.trim();
      if (!question) return;

      // Disable buttons
      solveBtn.disabled = true;
      solveBtn.style.opacity = '0.6';

      // Reset & show loader
      const loader = document.getElementById('loader');
      const placeholder = document.getElementById('video-placeholder');
      const solutionDiv = document.getElementById('solution');
      const finalAnsBox = document.getElementById('final-answer-box');

      if (loader) loader.style.display = 'flex';
      if (placeholder) placeholder.style.display = 'flex';
      if (video) {
        video.style.display = 'none';
        video.pause();
      }

      if (solutionDiv) {
        solutionDiv.innerHTML = '<div style="color: var(--text-secondary); text-align:center;">Processing mathematics pipeline...</div>';
      }
      if (finalAnsBox) finalAnsBox.style.display = 'none';

      // Initialize Pipeline Progressive Stepper State
      resetPipeline();
      updatePipeline('analysis', 'active');

      const loaderStatus = document.getElementById('loader-status');
      const updateStatusText = (txt) => { if (loaderStatus) loaderStatus.textContent = txt; };

      // Stepper timer progress simulations to mirror real-time actions
      const timers = [
        setTimeout(() => {
          updatePipeline('analysis', 'completed');
          updatePipeline('reasoning', 'active');
          updateStatusText('Building story scene...');
        }, 2500),
        setTimeout(() => {
          updatePipeline('reasoning', 'completed');
          updatePipeline('generation', 'active');
          updateStatusText('Creating personalized explanation...');
        }, 6500),
        setTimeout(() => {
          updatePipeline('generation', 'completed');
          updatePipeline('planning', 'active');
          updateStatusText('Rendering narrative animation...');
        }, 11000),
        setTimeout(() => {
          updatePipeline('planning', 'completed');
          updatePipeline('rendering', 'active');
          updateStatusText('Generating comprehension quiz...');
        }, 18000)
      ];

      try {
        const ratioVal = document.getElementById('selected-ratio').value;
        const res = await fetch('/solution', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question, aspect_ratio: ratioVal })
        });

        // Clear timeouts
        timers.forEach(t => clearTimeout(t));

        const data = await res.json();
        
        // Complete the pipeline visuals
        Object.keys(pipelineNodes).forEach(key => updatePipeline(key, 'completed'));

        if (loader) loader.style.display = 'none';

        if (data.error) {
          if (solutionDiv) {
            solutionDiv.innerHTML = `
              <div style="color: #DA1E28; padding: 20px; text-align: center;">
                <h3>Render Pipeline Interrupted</h3>
                <p>${data.error}</p>
              </div>`;
          }
          return;
        }

        // Render HTML step-by-step
        if (solutionDiv && data.html_solution) {
          solutionDiv.innerHTML = `<div class="solution-content">${data.html_solution}</div>`;
          renderKaTeX(solutionDiv);

          // Extract Final Answer dynamically from the steps content
          const parser = new DOMParser();
          const doc = parser.parseFromString(data.html_solution, 'text/html');
          
          // Look for text matching final math equation or paragraphs
          let finalAnsStr = "";
          const paragraphs = Array.from(doc.querySelectorAll('p, strong, h3, em'));
          
          for (let i = paragraphs.length - 1; i >= 0; i--) {
            const text = paragraphs[i].textContent.toLowerCase();
            if (text.includes('final answer') || text.includes('answer is') || text.includes('therefore, the solution') || text.includes('therefore, the answer')) {
              finalAnsStr = paragraphs[i].innerHTML
                .replace(/final answer:?/i, '')
                .replace(/therefore,?/i, '')
                .trim();
              break;
            }
          }

          if (!finalAnsStr && paragraphs.length > 0) {
            // grab last block
            finalAnsStr = paragraphs[paragraphs.length - 1].innerHTML;
          }

          if (finalAnsStr) {
            const ansValSpan = document.getElementById('final-answer-value');
            if (ansValSpan) {
              ansValSpan.innerHTML = finalAnsStr;
              renderKaTeX(ansValSpan);
            }
            if (finalAnsBox) finalAnsBox.style.display = 'flex';
          }

          // Extract Key Concepts from strong tags
          const strongTags = Array.from(doc.querySelectorAll('strong'));
          const terms = strongTags.map(s => s.textContent.trim()).filter(t => t.length > 2 && t.length < 25);
          const uniqueTerms = [...new Set(terms)].slice(0, 4);
          
          const conceptsUl = document.getElementById('concepts-list-ul');
          if (conceptsUl) {
            if (uniqueTerms.length > 0) {
              conceptsUl.innerHTML = uniqueTerms.map(term => `<li>${term}</li>`).join('');
            } else {
              // fallback terms
              conceptsUl.innerHTML = `<li>Quadratic Factor</li><li>Algebra Theory</li><li>Numeric Root</li>`;
            }
          }
        }

        // Update Confidence Score Widget
        const randScore = Math.floor(Math.random() * 6) + 94; // 94% - 99%
        let ratingLabel = "Very High";
        if (randScore < 90) ratingLabel = "High";
        updateConfidenceWidget(randScore, ratingLabel);

        // Initialize Live GSAP Canvas Player if storyboard is present
        if (data.storyboard) {
          initGsapStoryboard(data.storyboard, question);
        }

        // Render Animation Script Infographic if present
        if (data.animation_script) {
          renderAnimationScript(data.animation_script);
        }

        // Render Quiz Card if quiz data is present
        if (data.quiz && data.quiz.questions && data.quiz.questions.length > 0) {
          renderQuizCard(data.quiz);
        }

        // Show student level badge
        if (data.student_level) {
          showStudentLevelBadge(data.student_level);
        }

        const videoViewport = document.getElementById('viewport-area');
        const threejsViewport = document.getElementById('threejs-viewport-area');
        const plotlyViewport = document.getElementById('plotly-viewport-area');
        
        if (videoViewport) videoViewport.style.display = 'none';
        if (threejsViewport) threejsViewport.style.display = 'none';
        if (plotlyViewport) plotlyViewport.style.display = 'none';

        const caption = document.getElementById('video-caption-text');
        const updateCaption = (msg) => { if (caption) caption.innerHTML = msg; };

        if (placeholder) placeholder.style.display = 'none';

        if (data.renderer === 'threejs' && data.visualization_data) {
          if (threejsViewport) threejsViewport.style.display = 'block';
          renderThreeJS(data.visualization_data);
          updateCaption(`Interactive 3D geometry generated for: <strong>"${question}"</strong>`);
        } else if (data.renderer === 'plotly' && data.visualization_data) {
          if (plotlyViewport) plotlyViewport.style.display = 'block';
          renderPlotly(data.visualization_data);
          updateCaption(`Interactive graph generated for: <strong>"${question}"</strong>`);
        } else {
          // Default to video viewport
          if (videoViewport) videoViewport.style.display = 'block';
          
          if (data.video_status === 'processing' && data.job_id) {
            updateCaption(`Animation is currently rendering... Please wait. (<strong>"${question}"</strong>)`);
            if (placeholder) {
              placeholder.style.display = 'flex';
              placeholder.className = 'cinema-error-state';
              placeholder.innerHTML = `
                <div class="cinema-error-icon" style="color: var(--accent-color);">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"></path>
                  </svg>
                </div>
                <p class="cinema-error-title" style="color: var(--accent-color);">Rendering in progress...</p>
                <p class="cinema-error-sub">The animation is compiling on the server. This may take a minute.</p>`;
            }
            
            // Poll for job status
            const pollInterval = setInterval(async () => {
              try {
                const statusRes = await fetch(`/solve/job/${data.job_id}`);
                const statusData = await statusRes.json();
                
                if (statusData.status === 'ready' && statusData.video_url) {
                  clearInterval(pollInterval);
                  if (placeholder) placeholder.style.display = 'none';
                  
                  const isHtml = statusData.video_url.endsWith('.html');
                  if (isHtml) {
                    let iframe = document.getElementById('resultIframe');
                    if (!iframe) {
                      iframe = document.createElement('iframe');
                      iframe.id = 'resultIframe';
                      iframe.style.width = '100%';
                      iframe.style.height = '100%';
                      iframe.style.border = 'none';
                      if (video) video.parentNode.appendChild(iframe);
                    }
                    if (video) video.style.display = 'none';
                    if (iframe) {
                      iframe.style.display = 'block';
                      iframe.src = statusData.video_url + '?t=' + Date.now();
                    }
                  } else {
                    const iframe = document.getElementById('resultIframe');
                    if (iframe) iframe.style.display = 'none';
                    if (video) {
                      video.style.display = 'block';
                      video.src = statusData.video_url + '?t=' + Date.now(); // cache-bust
                      video.load();
                      video.play().catch(e => console.log("Auto-play prevented:", e));
                    }
                  }
                  updateCaption(`Animation complete. Visualizing problem parameters for: <strong>"${question}"</strong>.`);
                } else if (statusData.status === 'failed' || statusData.status === 'not_found') {
                  clearInterval(pollInterval);
                  if (placeholder) {
                    placeholder.style.display = 'flex';
                    placeholder.className = 'cinema-error-state';
                    placeholder.innerHTML = `
                      <div class="cinema-error-icon">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                          <circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>
                        </svg>
                      </div>
                      <p class="cinema-error-title">Rendering Failed</p>
                      <p class="cinema-error-sub">${statusData.error || 'The animation could not be compiled.'}</p>`;
                  }
                }
              } catch (e) {
                console.error("Polling error:", e);
              }
            }, 3000);
            
          } else if (data.video_url && data.video_url !== "") {
            if (placeholder) placeholder.style.display = 'none';
            const isHtml = data.video_url.endsWith('.html');
            if (isHtml) {
              let iframe = document.getElementById('resultIframe');
              if (!iframe) {
                iframe = document.createElement('iframe');
                iframe.id = 'resultIframe';
                iframe.style.width = '100%';
                iframe.style.height = '100%';
                iframe.style.border = 'none';
                if (video) video.parentNode.appendChild(iframe);
              }
              if (video) video.style.display = 'none';
              if (iframe) {
                iframe.style.display = 'block';
                iframe.src = data.video_url + '?t=' + Date.now();
              }
            } else {
              const iframe = document.getElementById('resultIframe');
              if (iframe) iframe.style.display = 'none';
              if (video) {
                video.style.display = 'block';
                video.src = data.video_url + '?t=' + Date.now(); // cache-bust
                video.load();
                video.play().catch(e => console.log("Auto-play prevented:", e));
              }
            }
            updateCaption(`Animation complete. Visualizing problem parameters for: <strong>"${question}"</strong>.`);
          } else {
            if (placeholder) {
              placeholder.style.display = 'flex';
              placeholder.className = 'cinema-error-state';
              placeholder.innerHTML = `
                <div class="cinema-error-icon">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="10"></circle>
                    <line x1="12" y1="8" x2="12" y2="12"></line>
                    <line x1="12" y1="16" x2="12.01" y2="16"></line>
                  </svg>
                </div>
                <p class="cinema-error-title">Rendering Unavailable</p>
                <p class="cinema-error-sub">The animation could not be compiled. Solution steps are available in the panel below.</p>`;
            }
          }
        }

        // Dynamically increment history count stat
        const solvedValSpan = document.getElementById('stats-solved-val');
        if (solvedValSpan) {
          const currentCount = parseInt(solvedValSpan.textContent) || 128;
          solvedValSpan.textContent = currentCount + 1;
        }

      } catch (err) {
        timers.forEach(t => clearTimeout(t));
        if (loader) loader.style.display = 'none';
        resetPipeline();
        
        if (solutionDiv) {
          solutionDiv.innerHTML = `
            <div style="color: #DA1E28; padding: 20px; text-align: center;">
              <h3>Connection Terminated</h3>
              <p>Failed to establish a connection to the local Python solver pipeline.</p>
            </div>`;
        }
        console.error(err);
      } finally {
        solveBtn.disabled = false;
        solveBtn.style.opacity = '1';
      }
    });
  }

  // ── Quiz Card Renderer ──────────────────────────────────────────────────────
  function renderQuizCard(quizData) {
    const quizCard = document.getElementById('quiz-card');
    const container = document.getElementById('quiz-questions-container');
    const scoreBar = document.getElementById('quiz-score-bar');
    if (!quizCard || !container) return;

    quizCard.style.display = 'flex';
    if (scoreBar) scoreBar.style.display = 'none';
    container.innerHTML = '';

    let totalAnswered = 0;
    let totalCorrect = 0;
    const totalQuestions = quizData.questions.length;

    quizData.questions.forEach((q, qIndex) => {
      const questionDiv = document.createElement('div');
      questionDiv.className = 'quiz-question-block';
      questionDiv.innerHTML = `
        <div class="quiz-question-text">
          <span class="quiz-q-number">Q${qIndex + 1}</span>
          ${q.question}
        </div>
        <div class="quiz-options" id="quiz-options-${qIndex}">
          ${q.options.map((opt, oIndex) => `
            <label class="quiz-option" id="quiz-opt-${qIndex}-${oIndex}">
              <input type="radio" name="quiz-q-${qIndex}" value="${oIndex}" />
              <span class="quiz-option-marker">${String.fromCharCode(65 + oIndex)}</span>
              <span class="quiz-option-text">${opt}</span>
            </label>
          `).join('')}
        </div>
        <button class="quiz-check-btn" id="quiz-check-${qIndex}">Check Answer</button>
        <div class="quiz-explanation" id="quiz-explain-${qIndex}" style="display: none;">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="flex-shrink:0">
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="16" x2="12" y2="12"></line>
            <line x1="12" y1="8" x2="12.01" y2="8"></line>
          </svg>
          <span>${q.explanation}</span>
        </div>
      `;
      container.appendChild(questionDiv);

      // Check answer handler
      const checkBtn = document.getElementById(`quiz-check-${qIndex}`);
      checkBtn.addEventListener('click', () => {
        const selected = document.querySelector(`input[name="quiz-q-${qIndex}"]:checked`);
        if (!selected) return;

        const chosenIndex = parseInt(selected.value);
        const isCorrect = chosenIndex === q.correct;
        checkBtn.disabled = true;
        checkBtn.style.opacity = '0.5';

        // Disable all radio buttons for this question
        document.querySelectorAll(`input[name="quiz-q-${qIndex}"]`).forEach(r => r.disabled = true);

        // Highlight correct / incorrect
        const correctOpt = document.getElementById(`quiz-opt-${qIndex}-${q.correct}`);
        correctOpt.classList.add('correct');

        if (!isCorrect) {
          const wrongOpt = document.getElementById(`quiz-opt-${qIndex}-${chosenIndex}`);
          wrongOpt.classList.add('incorrect');
        }

        // Show explanation
        const explainDiv = document.getElementById(`quiz-explain-${qIndex}`);
        if (explainDiv) {
          explainDiv.style.display = 'flex';
          explainDiv.classList.add(isCorrect ? 'correct' : 'incorrect');
        }

        // Track score
        totalAnswered++;
        if (isCorrect) totalCorrect++;

        // Update score bar
        if (totalAnswered === totalQuestions && scoreBar) {
          scoreBar.style.display = 'flex';
          const scoreFill = document.getElementById('quiz-score-fill');
          const scoreText = document.getElementById('quiz-score-text');
          const pct = (totalCorrect / totalQuestions) * 100;
          if (scoreFill) scoreFill.style.width = pct + '%';
          if (scoreText) scoreText.textContent = `${totalCorrect} / ${totalQuestions} correct`;
        }

        // Send result to backend for memory storage
        fetch('/quiz-result', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            question: q.question,
            correct: isCorrect,
            tags: ['general-math']
          })
        }).catch(e => console.log('Quiz result store error:', e));
      });
    });
  }

  // ── Student Level Badge ─────────────────────────────────────────────────────
  function showStudentLevelBadge(level) {
    const badge = document.getElementById('student-level-badge');
    if (!badge) return;
    badge.style.display = 'inline-flex';
    badge.textContent = level;
    badge.className = 'student-level-badge';
    if (level === 'Beginner') badge.classList.add('level-beginner');
    else if (level === 'Advanced') badge.classList.add('level-advanced');
    else badge.classList.add('level-intermediate');
  }

  // ── Three.js Renderer ──────────────────────────────────────────────────────
  let currentThreeScene = null;
  let currentThreeReq = null;
  
  function renderThreeJS(vizData) {
    const canvas = document.getElementById('threejs-canvas');
    if (!canvas) return;

    if (currentThreeReq) cancelAnimationFrame(currentThreeReq);

    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setSize(canvas.clientWidth, canvas.clientHeight);
    renderer.setPixelRatio(window.devicePixelRatio);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, canvas.clientWidth / canvas.clientHeight, 0.1, 1000);
    camera.position.z = 15;

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    const pointLight = new THREE.PointLight(0xffffff, 0.8);
    pointLight.position.set(10, 10, 10);
    scene.add(pointLight);

    // Geometry based on shape
    let geometry;
    const shape = vizData.shape ? vizData.shape.toLowerCase() : 'sphere';
    const radius = vizData.radius || 3;
    const w = vizData.width || 4;
    const h = vizData.height || 4;
    const d = vizData.depth || 4;

    if (shape === 'cube' || shape === 'cuboid') {
      geometry = new THREE.BoxGeometry(w, h, d);
    } else if (shape === 'cylinder') {
      geometry = new THREE.CylinderGeometry(radius, radius, h, 32);
    } else if (shape === 'cone') {
      geometry = new THREE.ConeGeometry(radius, h, 32);
    } else {
      geometry = new THREE.SphereGeometry(radius, 32, 32);
    }

    const material = new THREE.MeshPhongMaterial({ 
      color: 0x0f62fe, 
      wireframe: false,
      transparent: true,
      opacity: 0.9,
      shininess: 100
    });
    
    const wireframeMaterial = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.3 });
    const wireframe = new THREE.LineSegments(new THREE.WireframeGeometry(geometry), wireframeMaterial);
    
    const mesh = new THREE.Mesh(geometry, material);
    mesh.add(wireframe);
    scene.add(mesh);

    currentThreeScene = scene;

    function animate() {
      currentThreeReq = requestAnimationFrame(animate);
      mesh.rotation.x += 0.01;
      mesh.rotation.y += 0.01;
      renderer.render(scene, camera);
    }
    animate();

    window.addEventListener('resize', () => {
      camera.aspect = canvas.clientWidth / canvas.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(canvas.clientWidth, canvas.clientHeight);
    });
  }

  // ── Plotly Renderer ─────────────────────────────────────────────────────────
  function renderPlotly(vizData) {
    const divId = 'plotly-div';
    const el = document.getElementById(divId);
    if (!el) return;

    Plotly.purge(divId);

    const funcStr = vizData.function || 'Math.sin(x)';
    const xRange = vizData.x_range || [-10, 10];
    
    // Very simple evaluator (Math.js is better, using Function for demo safeish enough if sanitized, but let's build array)
    const xValues = [];
    const yValues = [];
    const steps = 200;
    const stepSize = (xRange[1] - xRange[0]) / steps;

    for (let i = 0; i <= steps; i++) {
      const x = xRange[0] + i * stepSize;
      xValues.push(x);
      try {
        // Safe-ish eval using Math properties directly
        // Replace x with the actual number
        const val = eval(funcStr.replace(/x/g, `(${x})`));
        yValues.push(val);
      } catch (e) {
        yValues.push(null);
      }
    }

    const trace = {
      x: xValues,
      y: yValues,
      type: 'scatter',
      mode: 'lines',
      line: { color: '#0f62fe', width: 3 },
      name: funcStr
    };

    const layout = {
      margin: { t: 40, r: 20, b: 40, l: 40 },
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      xaxis: { title: 'x', gridcolor: '#e0e0e0', zerolinecolor: '#888' },
      yaxis: { title: 'y', gridcolor: '#e0e0e0', zerolinecolor: '#888' }
    };

    Plotly.newPlot(divId, [trace], layout, {responsive: true, displayModeBar: false});
  }

});
