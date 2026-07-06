function renderMiniMap(pathWithDetails, selectedFloor) {
    const miniMap = document.getElementById('mini-map');
    if (!miniMap) return;

    // Clear previous drawables but keep background rect (assumed first child)
    const existing = Array.from(miniMap.children).slice(1);
    existing.forEach(el => el.remove());

    // Filter nodes by selected floor
    let nodes = (pathWithDetails || []).filter(p => p && p.x != null && p.y != null);
    
    if (selectedFloor !== null && selectedFloor !== undefined) {
        nodes = nodes.filter(p => p.floor_number === selectedFloor);
    }

    if (!nodes.length) {
        // Show empty message
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', '250');
        text.setAttribute('y', '250');
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '14');
        text.setAttribute('fill', '#999');
        text.textContent = selectedFloor !== null ? `No rooms on Floor ${selectedFloor}` : 'No route data';
        miniMap.appendChild(text);
        return;
    }

    // Normalize coordinates into SVG viewBox (0..500) with padding
    const PAD = 30;
    const VIEW_W = 500;
    const VIEW_H = 500;

    let xs = nodes.map(n => Number(n.x));
    let ys = nodes.map(n => Number(n.y));
    const minX = Math.min(...xs);
    const maxX = Math.max(...xs);
    const minY = Math.min(...ys);
    const maxY = Math.max(...ys);

    const dataW = Math.max(1, maxX - minX);
    const dataH = Math.max(1, maxY - minY);

    const scaleX = (VIEW_W - PAD * 2) / dataW;
    const scaleY = (VIEW_H - PAD * 2) / dataH;
    const scale = Math.min(scaleX, scaleY);

    function toSvgX(x) { return Math.round(PAD + (Number(x) - minX) * scale); }
    function toSvgY(y) { return Math.round(PAD + (Number(y) - minY) * scale); }

    // Draw connections between adjacent nodes on same floor
    for (let i = 0; i < nodes.length - 1; i++) {
        const a = nodes[i];
        const b = nodes[i + 1];
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', toSvgX(a.x));
        line.setAttribute('y1', toSvgY(a.y));
        line.setAttribute('x2', toSvgX(b.x));
        line.setAttribute('y2', toSvgY(b.y));
        line.setAttribute('stroke', 'rgba(13,110,253,0.7)');
        line.setAttribute('stroke-width', '3');
        line.setAttribute('stroke-linecap', 'round');
        miniMap.appendChild(line);
    }

    // Draw nodes
    nodes.forEach((room, idx) => {
        const cx = toSvgX(room.x);
        const cy = toSvgY(room.y);
        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', cx);
        circle.setAttribute('cy', cy);
        circle.setAttribute('r', idx === 0 || idx === nodes.length - 1 ? '10' : '7');
        circle.setAttribute('fill', idx === 0 ? '#28a745' : idx === nodes.length - 1 ? '#dc3545' : '#0d6efd');
        circle.setAttribute('opacity', '0.95');
        circle.setAttribute('cursor', 'pointer');
        miniMap.appendChild(circle);

        // Add tooltip on hover
        circle.addEventListener('mouseover', () => {
            circle.setAttribute('r', '13');
            circle.setAttribute('opacity', '1');
        });
        circle.addEventListener('mouseout', () => {
            circle.setAttribute('r', idx === 0 || idx === nodes.length - 1 ? '10' : '7');
            circle.setAttribute('opacity', '0.95');
        });

        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', cx);
        text.setAttribute('y', cy - 12);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '11');
        text.setAttribute('fill', '#222');
        text.setAttribute('font-weight', '500');
        text.setAttribute('pointer-events', 'none');
        text.textContent = room.room_name || '';
        miniMap.appendChild(text);
    });
}

function showToast(type, message) {
    const container = document.getElementById('toast-container');
    if (!container) {
        // Fallback to alert if container missing
        alert(message);
        return;
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    window.setTimeout(() => {
        toast.classList.add('toast-exit');
        window.setTimeout(() => toast.remove(), 250);
    }, 3200);
}

let __smartNavSpeakingUtterance = null;
let __smartNavMuted = false;
let __smartNavPendingSpeechText = '';
let __smartNavReadOnUnmute = false;

function setVoiceMuted(isMuted, shouldPersist = true) {
    __smartNavMuted = Boolean(isMuted);

    const voiceBtn = document.getElementById('voice-btn');
    const icon = voiceBtn ? voiceBtn.querySelector('i') : null;

    if (voiceBtn) {
        voiceBtn.classList.toggle('is-muted', __smartNavMuted);
        voiceBtn.setAttribute('aria-pressed', __smartNavMuted ? 'true' : 'false');
        voiceBtn.setAttribute('aria-label', __smartNavMuted ? 'Unmute voice guidance' : 'Mute voice guidance');
        voiceBtn.setAttribute('title', __smartNavMuted ? 'Unmute voice guidance' : 'Mute voice guidance');
    }

    if (icon) {
        icon.className = __smartNavMuted ? 'fa-solid fa-volume-off' : 'fa-solid fa-volume-high';
    }

    if (__smartNavMuted) {
        stopVoice();
    }

    if (shouldPersist) {
        try {
            localStorage.setItem('smartNav.voiceMuted', __smartNavMuted ? '1' : '0');
        } catch (e) {
            // ignore storage errors
        }
    }
}

function initVoiceMuteState() {
    try {
        setVoiceMuted(localStorage.getItem('smartNav.voiceMuted') === '1', false);
    } catch (e) {
        setVoiceMuted(false, false);
    }
}

function getRouteSpeechText(textOverride) {
    const pathText = document.getElementById('path-text');
    return (textOverride ?? (pathText ? (pathText.innerText || '').trim() : '')).trim();
}

function speakPath(textOverride, options = {}) {
    const text = getRouteSpeechText(textOverride);

    if (!text) {
        showToast('error', 'Calculate a route first.');
        return;
    }

    __smartNavPendingSpeechText = text;

    if (__smartNavMuted && !options.force) {
        __smartNavReadOnUnmute = true;
        return;
    }

    if (!window.speechSynthesis) {
        showToast('error', 'Voice navigation is not supported in this browser.');
        return;
    }

    try {
        window.speechSynthesis.cancel();
    } catch (e) {
        // ignore
    }

    const speech = new SpeechSynthesisUtterance();
    speech.text = `Your route is: ${text}`;
    speech.lang = 'en-US';
    speech.rate = 0.92;
    speech.volume = 1;
    speech.onend = () => {
        if (__smartNavSpeakingUtterance === speech) {
            __smartNavSpeakingUtterance = null;
        }
    };
    speech.onerror = speech.onend;

    __smartNavSpeakingUtterance = speech;
    __smartNavReadOnUnmute = false;
    window.speechSynthesis.speak(speech);
}

function stopVoice() {
    if (!window.speechSynthesis) return;
    try {
        window.speechSynthesis.cancel();
    } catch (e) {
        // ignore
    }
    __smartNavSpeakingUtterance = null;
}

function toggleDarkMode() {
    const isDark = document.body.classList.toggle("dark-mode");

    try {
        localStorage.setItem("smartNav.darkMode", isDark ? "1" : "0");
    } catch (e) {
        // ignore storage errors
    }
}


(function initDarkMode() {
    try {
        const v = localStorage.getItem("smartNav.darkMode");
        if (v === "1") {
            document.body.classList.add("dark-mode");
        }
    } catch (e) {
        // ignore storage errors
    }
})();


function filterRooms(inputId, selectId) {
    const input = document.getElementById(inputId);
    const select = document.getElementById(selectId);

    if (!input || !select) {
        return;
    }

    const filter = input.value.toUpperCase();
    const options = select.getElementsByTagName("option");

    for (let i = 0; i < options.length; i++) {
        const txtValue = options[i].textContent || options[i].innerText;
        options[i].style.display = txtValue.toUpperCase().includes(filter)
            ? ""
            : "none";
    }
}

function formatStep(i, node) {
    return `${i + 1}. ${node}`;
}

function setRouteLoading(isLoading) {
    const resultHeader = document.getElementById('route-result');
    const loadingBox = document.getElementById('route-loading');
    const animationEl = document.getElementById('route-animation');
    const stepsList = document.getElementById('route-steps');
    const submitBtn = document.getElementById('route-submit');

    // In new layout, route-loading is inside steps panel; route-result may not exist.
    if (loadingBox) loadingBox.style.display = isLoading ? 'block' : 'none';
    if (animationEl) animationEl.style.display = isLoading ? 'none' : 'flex';
    if (stepsList && !isLoading) stepsList.style.opacity = '1';
    if (submitBtn) submitBtn.disabled = isLoading;
}

let __currentFloor = null;
let __allPathSteps = [];

function updateFloorTabs(floors, allSteps) {
    const tabsEl = document.getElementById('floor-tabs');
    if (!tabsEl) return;

    tabsEl.innerHTML = '';
    __allPathSteps = allSteps || [];

    const unique = Array.from(new Set(floors || [])).sort((a, b) => a - b);
    if (!unique.length) {
        const t = document.createElement('span');
        t.className = 'floor-tab is-active';
        t.textContent = 'All';
        tabsEl.appendChild(t);
        __currentFloor = null;
        renderMiniMap(__allPathSteps, null);
        return;
    }

    unique.forEach((floorNumber, idx) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `floor-tab ${idx === 0 ? 'is-active' : ''}`;
        btn.textContent = `Floor ${floorNumber}`;
        btn.dataset.floor = String(floorNumber);
        btn.addEventListener('click', () => {
            tabsEl.querySelectorAll('.floor-tab').forEach((b) => b.classList.remove('is-active'));
            btn.classList.add('is-active');
            __currentFloor = floorNumber;
            renderMiniMap(__allPathSteps, floorNumber);
        });
        tabsEl.appendChild(btn);
    });

    __currentFloor = unique[0];
    renderMiniMap(__allPathSteps, __currentFloor);
}

function renderSteps(steps) {
    const stepsEl = document.getElementById('route-steps');
    const stepsMeta = document.getElementById('steps-meta');
    const animationEl = document.getElementById('route-animation');
    const pathText = document.getElementById('path-text');

    if (!stepsEl || !pathText) return;

    stepsEl.innerHTML = '';
    animationEl && (animationEl.innerHTML = '');

    // Ensure steps is an array and handle different data formats
    const validSteps = (steps || []).map((s) => {
        if (typeof s === 'string') {
            return { room_name: s, floor_name: '' };
        }
        return s || {};
    });

    const nodes = validSteps.map((s) => s.room_name || s.node || 'Unknown');
    pathText.textContent = nodes.join(' then ');
    __smartNavPendingSpeechText = pathText.textContent;

    stepsMeta && (stepsMeta.textContent = `${validSteps.length} steps`);

    validSteps.forEach((step, idx) => {
        const stepText = step.room_name || step.node || 'Unknown Room';
        const li = document.createElement('div');
        li.className = `step-card ${idx === 0 ? 'is-active' : ''}`;
        li.innerHTML = `
            <div class="step-index">${idx + 1}</div>
            <div class="step-content">
                <div class="step-title">${stepText}</div>
                <div class="step-subtitle">${step.floor_name ? `(${step.floor_name})` : ''}</div>
            </div>
        `;
        stepsEl.appendChild(li);

        if (animationEl) {
            const pill = document.createElement('span');
            pill.className = 'route-node';
            pill.textContent = stepText;
            animationEl.appendChild(pill);
            if (idx !== validSteps.length - 1) {
                const arrow = document.createElement('span');
                arrow.className = 'route-arrow';
                arrow.setAttribute('aria-hidden', 'true');
                arrow.textContent = '->';
                animationEl.appendChild(arrow);
            }
        }
    });

    if (animationEl) animationEl.style.display = 'flex';
}

let __chatMessages = [];

function renderChatMessages() {
    const chatEl = document.getElementById('agent-chat');
    if (!chatEl) return;

    chatEl.innerHTML = '';
    __chatMessages.forEach((message) => {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${message.role}`;
        bubble.textContent = message.text;
        chatEl.appendChild(bubble);
    });

    chatEl.scrollTop = chatEl.scrollHeight;
}

function addChatMessage(role, text) {
    const cleanText = (text || '').trim();
    if (!cleanText) return;

    __chatMessages.push({ role, text: cleanText });
    renderChatMessages();
}

function buildAssistantReply(data, fallbackSource, fallbackDestination, promptText) {
    if (!data || !data.success) {
        return data && data.message ? data.message : 'I could not plan that route yet.';
    }

    const source = data.agent && data.agent.source ? data.agent.source : fallbackSource;
    const destination = data.agent && data.agent.destination ? data.agent.destination : fallbackDestination;
    const distance = data.distance != null ? `${data.distance} meters` : 'a route';
    const memoryNote = data.agent && data.agent.memory_used ? ' I reused your previous route context.' : '';

    return `Route ready from ${source} to ${destination}. Distance: ${distance}.${memoryNote}`;
}

function handleRouteSubmit() {
    const form = document.getElementById('route-form');
    if (!form) return;

    const srcSelect = document.getElementById('source');
    const dstSelect = document.getElementById('destination');
    const agentQuery = document.getElementById('agent-query');
    const routeModeInput = form.querySelector('input[name="route_mode"]:checked');
    const voiceAuto = document.getElementById('voice_auto');

    if (!srcSelect || !dstSelect) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const source = srcSelect.value;
        const destination = dstSelect.value;
        const message = agentQuery ? agentQuery.value.trim() : '';

        if (message) {
            addChatMessage('user', message);
        }

        if (!message && (!source || !destination)) {
            showToast('error', 'Ask the AI agent or select both source and destination rooms.');
            return;
        }
        if (source && destination && source === destination) {
            showToast('error', 'Source and destination must be different rooms.');
            return;
        }

        const mode = routeModeInput ? routeModeInput.value : 'fast';
        void mode; // placeholder for future API enhancement

        setRouteLoading(true);
        try {
            const url = new URL('/api/v1/agent/navigate/', window.location.origin);
            const res = await fetch(url.toString(), {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    source,
                    destination,
                    message,
                    route_mode: mode,
                }),
            });
            const data = await res.json();

            console.log('Navigation Agent Response:', data);

            if (!data.success) {
                addChatMessage('assistant', data.message || 'I could not plan that route yet.');
                showToast('error', data.message || 'No path found.');
                setRouteLoading(false);
                return;
            }

            const title = document.getElementById('route-title');
            const distanceEl = document.getElementById('route-distance');
            const resolvedSource = data.agent && data.agent.source ? data.agent.source : source;
            const resolvedDestination = data.agent && data.agent.destination ? data.agent.destination : destination;

            title && (title.textContent = `${resolvedSource} to ${resolvedDestination}`);
            if (distanceEl) distanceEl.textContent = `${data.distance} meters`;

            // The API returns path as array of room objects with floor info
            const path = data.path || [];
            const floors = data.floors || [];
            
            console.log('Path from API:', path);
            console.log('Floors from API:', floors);
            
            // Ensure path is array of objects with room_name property
            const steps = (path || []).map((item) => {
                // Safely extract room name as string
                let roomName = 'Unknown';
                if (typeof item === 'string') {
                    roomName = item;
                } else if (typeof item === 'object' && item !== null) {
                    roomName = item.room_name || item.node || 'Unknown Room';
                }
                
                return {
                    room_name: roomName,
                    floor_name: (item && item.floor_name) ? String(item.floor_name) : '',
                    floor_number: (item && item.floor_number) ? item.floor_number : null,
                    x: (item && item.x !== undefined) ? item.x : null,
                    y: (item && item.y !== undefined) ? item.y : null,
                };
            });

            console.log('Steps for rendering:', steps);

            renderSteps(steps);
            updateFloorTabs(floors, steps);
            addChatMessage('assistant', buildAssistantReply(data, source, destination, message));

            if (agentQuery) {
                agentQuery.value = '';
            }

            if (voiceAuto && voiceAuto.checked) {
                speakPath();
            } else {
                __smartNavReadOnUnmute = false;
            }

            setRouteLoading(false);
        } catch (err) {
            console.error(err);
            showToast('error', 'Error while calculating the route.');
            setRouteLoading(false);
        }
    });

    initVoiceMuteState();

    const voiceBtn = document.getElementById('voice-btn');
    if (voiceBtn) {
        voiceBtn.addEventListener('click', () => {
            setVoiceMuted(!__smartNavMuted);

            if (!__smartNavMuted) {
                const voiceAuto = document.getElementById('voice_auto');
                const shouldReadOnUnmute = !voiceAuto || voiceAuto.checked || __smartNavReadOnUnmute;
                if (shouldReadOnUnmute && __smartNavPendingSpeechText) {
                    speakPath(__smartNavPendingSpeechText, { force: true });
                }
            }

            showToast('success', __smartNavMuted ? 'Voice guidance muted.' : 'Voice guidance unmuted.');
        });
    }

    const copyBtn = document.getElementById('copy-steps-btn');
    if (copyBtn) {
        copyBtn.addEventListener('click', async () => {
            const pathText = document.getElementById('path-text');
            const text = pathText ? (pathText.innerText || '').trim() : '';
            if (!text) {
                showToast('error', 'Calculate a route first.');
                return;
            }
            try {
                await navigator.clipboard.writeText(text);
                showToast('success', 'Steps copied to clipboard.');
            } catch (e) {
                showToast('error', 'Copy failed in this browser.');
            }
        });
    }
}

(function initRouteEnhancements() {
    if (document.getElementById('route-form')) {
        handleRouteSubmit();
    }
})();

