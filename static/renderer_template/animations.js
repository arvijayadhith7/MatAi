window.playTimeline = async function(storyboard) {
    const tl = gsap.timeline();
    
    for (const scene of storyboard.scenes) {
        // Create components for this scene
        const currentElements = [];
        for (const item of scene.items) {
            const el = window.renderComponent(item.id, item.component, item.props);
            if (el) currentElements.push({ el, anim: item.animation, duration: item.duration || 1 });
        }
        
        // Play entry animations
        for (const {el, anim, duration} of currentElements) {
            if (anim === 'fadeIn') {
                tl.to(el, {opacity: 1, duration: duration, ease: 'power2.out'}, "<");
            } else if (anim === 'slideIn') {
                gsap.set(el, {y: 100});
                tl.to(el, {opacity: 1, y: 0, duration: duration, ease: 'back.out'}, "<");
            } else {
                tl.set(el, {opacity: 1}, "<");
            }
        }
        
        // Wait for scene duration
        tl.to({}, {duration: scene.duration || 2});
        
        // Clear scene if not last
        if (scene !== storyboard.scenes[storyboard.scenes.length - 1]) {
            for (const {el} of currentElements) {
                tl.to(el, {opacity: 0, duration: 0.5}, "<");
            }
        }
    }
    
    // Add a flag for playwright to know when it's done
    tl.eventCallback("onComplete", () => {
        window.animationComplete = true;
    });
};
