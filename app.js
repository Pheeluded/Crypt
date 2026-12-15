(() => {
  const toy = document.getElementById("toy");
  const countEl = document.getElementById("count");
  const countWrap = document.querySelector(".count");

  let clicks = 0;
  let audioCtx = null;

  const ensureAudio = () => {
    if (!audioCtx) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      audioCtx = new Ctx();
    }
    if (audioCtx.state === "suspended") {
      audioCtx.resume();
    }
    return audioCtx;
  };

  const playClick = () => {
    const ctx = ensureAudio();
    if (!ctx) return;

    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    const filter = ctx.createBiquadFilter();

    osc.type = "triangle";
    osc.frequency.setValueAtTime(420, now);
    osc.frequency.exponentialRampToValueAtTime(180, now + 0.08);

    filter.type = "lowpass";
    filter.frequency.setValueAtTime(1800, now);

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(0.28, now + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.12);

    osc.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);

    osc.start(now);
    osc.stop(now + 0.14);

    const noiseBuffer = ctx.createBuffer(1, ctx.sampleRate * 0.04, ctx.sampleRate);
    const data = noiseBuffer.getChannelData(0);
    for (let i = 0; i < data.length; i += 1) {
      data[i] = (Math.random() * 2 - 1) * (1 - i / data.length);
    }
    const noise = ctx.createBufferSource();
    const noiseGain = ctx.createGain();
    noise.buffer = noiseBuffer;
    noiseGain.gain.setValueAtTime(0.08, now);
    noiseGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.04);
    noise.connect(noiseGain);
    noiseGain.connect(ctx.destination);
    noise.start(now);
  };

  const spawnRipple = () => {
    const face = toy.querySelector(".toy-face");
    if (!face) return;
    const ripple = document.createElement("span");
    ripple.className = "ripple";
    face.appendChild(ripple);
    ripple.addEventListener("animationend", () => ripple.remove());
  };

  const bumpCount = () => {
    clicks += 1;
    countEl.textContent = String(clicks);
    countWrap.classList.remove("is-bump");
    void countWrap.offsetWidth;
    countWrap.classList.add("is-bump");
  };

  const press = () => {
    toy.classList.add("is-pressed");
  };

  const release = (didClick) => {
    toy.classList.remove("is-pressed");
    if (!didClick) return;

    toy.classList.remove("is-pop");
    void toy.offsetWidth;
    toy.classList.add("is-pop");
    spawnRipple();
    bumpCount();
    playClick();
  };

  let armed = false;

  toy.addEventListener("pointerdown", (event) => {
    if (event.button != null && event.button !== 0) return;
    armed = true;
    toy.setPointerCapture?.(event.pointerId);
    press();
  });

  toy.addEventListener("pointerup", (event) => {
    if (!armed) return;
    armed = false;
    release(true);
    try {
      toy.releasePointerCapture?.(event.pointerId);
    } catch {
      /* ignore */
    }
  });

  toy.addEventListener("pointercancel", () => {
    armed = false;
    release(false);
  });

  toy.addEventListener("pointerleave", () => {
    if (!armed) return;
    armed = false;
    release(false);
  });

  toy.addEventListener("keydown", (event) => {
    if (event.key !== " " && event.key !== "Enter") return;
    event.preventDefault();
    if (event.repeat) return;
    press();
  });

  toy.addEventListener("keyup", (event) => {
    if (event.key !== " " && event.key !== "Enter") return;
    event.preventDefault();
    release(true);
  });
})();
