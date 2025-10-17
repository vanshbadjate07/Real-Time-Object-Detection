(() => {
  const startBtn = document.getElementById('startBtn');
  const stopBtn = document.getElementById('stopBtn');
  const streamImg = document.getElementById('stream');
  const confInput = document.getElementById('confInput');
  const imgszInput = document.getElementById('imgszInput');
  const placeholder = document.getElementById('placeholder');

  let currentSrc = '';
  let isStreaming = false;

  // Status indicator functions
  function showStatus(message, type = 'info', duration = 3000) {
    const existing = document.querySelector('.status-indicator');
    if (existing) existing.remove();
    
    const indicator = document.createElement('div');
    indicator.className = `status-indicator ${type}`;
    indicator.textContent = message;
    document.body.appendChild(indicator);
    
    setTimeout(() => {
      if (indicator.parentNode) {
        indicator.remove();
      }
    }, duration);
  }

  async function postJson(url) {
    try {
      const res = await fetch(url, { method: 'POST' });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      }
      return await res.json();
    } catch (e) {
      console.error('POST failed', e);
      showStatus(`Network error: ${e.message}`, 'error');
      return { ok: false, error: e.message };
    }
  }

  function buildFeedUrl() {
    const conf = parseFloat(confInput.value || '0.5');
    const imgsz = parseInt(imgszInput.value || '640');
    const params = new URLSearchParams({ conf: String(conf), imgsz: String(imgsz) });
    return `/video_feed?${params.toString()}`;
  }

  function startStreamTag() {
    const newSrc = buildFeedUrl();
    if (currentSrc !== newSrc) {
      currentSrc = newSrc;
      streamImg.src = newSrc;
    }
    
    // Hide placeholder when stream starts
    if (placeholder) {
      placeholder.classList.add('hidden');
    }
    
    // Handle image load events
    streamImg.onload = () => {
      if (!isStreaming) return;
      showStatus('Camera stream active', 'success', 2000);
    };
    
    streamImg.onerror = () => {
      if (!isStreaming) return;
      showStatus('Stream error - check camera permissions', 'error');
      placeholder?.classList.remove('hidden');
    };
  }

  function clearStreamTag() {
    streamImg.removeAttribute('src');
    streamImg.onload = null;
    streamImg.onerror = null;
    currentSrc = '';
    
    // Show placeholder when stream stops
    if (placeholder) {
      placeholder.classList.remove('hidden');
    }
  }

  startBtn?.addEventListener('click', async () => {
    startBtn.disabled = true;
    startBtn.textContent = 'Starting...';
    showStatus('Initializing camera...', 'info');
    
    const res = await postJson('/start');
    if (res.ok) {
      isStreaming = true;
      startStreamTag();
      stopBtn.disabled = false;
      startBtn.textContent = 'Start Camera';
    } else {
      startBtn.disabled = false;
      startBtn.textContent = 'Start Camera';
      isStreaming = false;
      showStatus(res.error || 'Failed to start camera', 'error');
    }
  });

  stopBtn?.addEventListener('click', async () => {
    stopBtn.disabled = true;
    stopBtn.textContent = 'Stopping...';
    isStreaming = false;
    
    const res = await postJson('/stop');
    clearStreamTag();
    startBtn.disabled = false;
    stopBtn.textContent = 'Stop Camera';
    showStatus('Camera stopped', 'info', 1500);
  });

  // Allow changing params on the fly by restarting the stream tag
  [confInput, imgszInput].forEach((el) => {
    el?.addEventListener('change', () => {
      if (isStreaming && !stopBtn.disabled) {
        startStreamTag();
        showStatus('Settings updated', 'info', 1500);
      }
    });
  });
  
  // Add input validation
  confInput?.addEventListener('input', (e) => {
    const value = parseFloat(e.target.value);
    if (value < 0) e.target.value = '0';
    if (value > 1) e.target.value = '1';
  });
  
  imgszInput?.addEventListener('input', (e) => {
    const value = parseInt(e.target.value);
    if (value < 320) e.target.value = '320';
    if (value > 1280) e.target.value = '1280';
  });
  
  // Handle page visibility changes (pause/resume on tab switch)
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && isStreaming) {
      // Optionally pause stream when tab is hidden to save resources
      console.log('Tab hidden - stream continues');
    } else if (!document.hidden && isStreaming) {
      console.log('Tab visible - stream active');
    }
  });
  
  // Initialize placeholder state
  if (placeholder) {
    placeholder.classList.remove('hidden');
  }
})();


