class ComponentLibrary {
    constructor() {
        this.tl = gsap.timeline();
    }

    renderScene(scene) {
        const container = document.getElementById('scene-container');
        
        if (scene.component === 'EquationCard') {
            const el = document.createElement('div');
            el.className = 'equation-card';
            el.innerHTML = katex.renderToString(scene.props.equation, { displayMode: true });
            container.appendChild(el);
            
            if (scene.animation === 'fadeIn') {
                this.tl.to(el, { opacity: 1, y: 0, duration: 1, ease: "power2.out" })
                       .to(el, { duration: 1 }) // Wait 1 sec
                       .to(el, { opacity: 0, y: -50, duration: 1, ease: "power2.in" });
            }
        } 
        else if (scene.component === 'AnswerCard') {
            const el = document.createElement('div');
            el.className = 'answer-card';
            // Scene answer could be missing, we should handle gracefully or use what's there
            el.innerHTML = "Final Answer: " + (scene.props.answer || scene.props.final_answer || '');
            container.appendChild(el);
            
            if (scene.animation === 'popIn') {
                this.tl.to(el, { opacity: 1, scale: 1, duration: 1, ease: "back.out(1.7)" })
                       .to(el, { duration: 2 }); // Wait 2 sec
            }
        }
        else if (scene.component === 'MilkTank') {
            const containerEl = document.createElement('div');
            containerEl.className = 'tank-container';
            
            const liquid = document.createElement('div');
            liquid.className = 'tank-liquid';
            
            const label = document.createElement('div');
            label.className = 'tank-label';
            label.innerText = scene.props.label || '';
            
            containerEl.appendChild(liquid);
            containerEl.appendChild(label);
            container.appendChild(containerEl);

            if (scene.animation === 'fadeInAndFill') {
                this.tl.to(containerEl, { opacity: 1, duration: 0.5 })
                       .to(liquid, { height: scene.props.fill + '%', duration: 1.5, ease: "power1.inOut" })
                       .to(containerEl, { duration: 1 });
            } else if (scene.animation === 'drain') {
                // assume it's already there
                containerEl.style.opacity = 1;
                liquid.style.height = scene.props.initialFill + '%';
                
                this.tl.to(liquid, { height: scene.props.fill + '%', duration: 1.5, ease: "power1.inOut" })
                       .to(containerEl, { duration: 1 });
            }
        }
        else if (scene.component === 'FractionBar') {
            const containerEl = document.createElement('div');
            containerEl.className = 'fraction-bar-container';
            
            const p1 = document.createElement('div');
            p1.className = 'fraction-part';
            p1.style.backgroundColor = '#ef4444'; // red
            p1.style.width = '0%';
            p1.innerText = scene.props.part1_label;
            
            const p2 = document.createElement('div');
            p2.className = 'fraction-part';
            p2.style.backgroundColor = '#3b82f6'; // blue
            p2.style.width = '0%';
            p2.innerText = scene.props.part2_label;
            
            containerEl.appendChild(p1);
            containerEl.appendChild(p2);
            container.appendChild(containerEl);

            if (scene.animation === 'split') {
                this.tl.to(containerEl, { opacity: 1, duration: 0.5 })
                       .to(p1, { width: scene.props.part1_pct + '%', duration: 1 })
                       .to(p2, { width: scene.props.part2_pct + '%', duration: 1 }, "<")
                       .to(containerEl, { duration: 1 });
            }
        }
    }

    run(scenes) {
        scenes.forEach(scene => this.renderScene(scene));
    }
}

window.ComponentLibrary = ComponentLibrary;
