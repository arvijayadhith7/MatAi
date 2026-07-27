const componentFactory = {
    EquationCard: (props) => {
        const div = document.createElement('div');
        div.className = 'component equation-card';
        div.innerHTML = `<div>${props.text || props.math}</div>`;
        if (props.x) div.style.left = `${props.x}px`;
        if (props.y) div.style.top = `${props.y}px`;
        return div;
    },
    Tank: (props) => {
        const container = document.createElement('div');
        container.className = 'component tank-container';
        
        const tank = document.createElement('div');
        tank.className = 'tank';
        
        const fill = document.createElement('div');
        fill.className = 'tank-fill';
        const fillPercentage = Math.min(100, Math.max(0, (props.fill / props.capacity) * 100));
        fill.style.height = `${fillPercentage}%`;
        fill.style.backgroundColor = props.color || '#3b82f6';
        
        tank.appendChild(fill);
        container.appendChild(tank);
        
        if (props.label) {
            const label = document.createElement('div');
            label.className = 'tank-label';
            label.innerText = props.label;
            container.appendChild(label);
        }
        
        if (props.x) container.style.left = `${props.x}px`;
        if (props.y) container.style.top = `${props.y}px`;
        
        return container;
    }
};

window.renderComponent = function(id, type, props) {
    if (!componentFactory[type]) {
        console.warn(`Unknown component type: ${type}`);
        return null;
    }
    const element = componentFactory[type](props);
    element.id = id;
    document.getElementById('scene-container').appendChild(element);
    return element;
};
