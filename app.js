(() => {
  const socket = document.getElementById("socket");
  const clicker = document.getElementById("clicker");
  const hint = document.getElementById("hint");
  const countEl = document.getElementById("count");
  const countWrap = document.querySelector(".count");
  const playfield = document.querySelector(".playfield");

  let clicks = 0;
  let seated = false;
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

  const tone = ({ type, startFreq, endFreq, duration, volume, filterFreq }) => {
    const ctx = ensureAudio();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    const filter = ctx.createBiquadFilter();

    osc.type = type;
    osc.frequency.setValueAtTime(startFreq, now);
    osc.frequency.exponentialRampToValueAtTime(Math.max(endFreq, 1), now + duration);

    filter.type = "lowpass";
    filter.frequency.setValueAtTime(filterFreq, now);

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(volume, now + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);

    osc.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + duration + 0.02);
  };

  const playSeat = () => {
    tone({
      type: "sine",
      startFreq: 220,
      endFreq: 140,
      duration: 0.12,
      volume: 0.2,
      filterFreq: 900,
    });
    tone({
      type: "triangle",
      startFreq: 520,
      endFreq: 260,
      duration: 0.09,
      volume: 0.12,
      filterFreq: 1600,
    });
  };

  const playClick = () => {
    const ctx = ensureAudio();
    if (!ctx) return;

    const now = ctx.currentTime;
    tone({
      type: "triangle",
      startFreq: 420,
      endFreq: 180,
      duration: 0.12,
      volume: 0.28,
      filterFreq: 1800,
    });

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

  const setHint = (text) => {
    hint.textContent = text;
  };

  const bumpCount = () => {
    clicks += 1;
    countEl.textContent = String(clicks);
    countWrap.classList.remove("is-waiting");
    countWrap.classList.remove("is-bump");
    void countWrap.offsetWidth;
    countWrap.classList.add("is-bump");
  };

  const spawnRipple = () => {
    const ripple = document.createElement("span");
    ripple.className = "ripple";
    socket.querySelector(".socket-well").appendChild(ripple);
    ripple.addEventListener("animationend", () => ripple.remove());
  };

  const overlapsSocket = (clientX, clientY) => {
    const rect = socket.getBoundingClientRect();
    const pad = Math.min(rect.width, rect.height) * 0.08;
    return (
      clientX >= rect.left + pad &&
      clientX <= rect.right - pad &&
      clientY >= rect.top + pad &&
      clientY <= rect.bottom - pad
    );
  };

  const seatClicker = () => {
    if (seated) return;
    seated = true;

    clicker.classList.remove("is-dragging");
    clicker.style.left = "";
    clicker.style.top = "";
    clicker.style.transform = "";
    clicker.classList.add("is-seated");
    clicker.setAttribute("aria-grabbed", "false");
    clicker.setAttribute(
      "aria-label",
      "Clicker isatt. Tryck för att klicka. Dubbelklicka för att ta ut."
    );

    socket.classList.remove("is-ready");
    socket.classList.add("is-loaded");
    socket.setAttribute("aria-label", "Clicker isatt. Tryck för att klicka.");

    countWrap.classList.remove("is-waiting");
    setHint("Tryck på Clickern. Dubbelklicka för att ta ut den.");
    playSeat();
  };

  const unseatClicker = () => {
    if (!seated) return;
    seated = false;
    suppressClick = true;

    socket.classList.remove("is-loaded", "is-pressed", "is-ready");
    clicker.classList.remove("is-seated", "is-pressed", "is-pop", "is-dragging");
    clicker.style.left = "";
    clicker.style.top = "";
    clicker.style.transform = "";
    clicker.setAttribute(
      "aria-label",
      "Liten Clicker. Dra den till fyrkanten för att sätta i."
    );
    socket.setAttribute("aria-label", "Fyrkantens hål. Droppa Clickern här.");
    countWrap.classList.add("is-waiting");
    setHint("Dra in den lilla Clickern i fyrkanten.");

    window.setTimeout(() => {
      suppressClick = false;
    }, 400);
  };

  const press = () => {
    if (!seated) return;
    socket.classList.add("is-pressed");
    clicker.classList.add("is-pressed");
  };

  /* --- drag to insert --- */
  let drag = null;
  let suppressClick = false;

  const startDrag = (event) => {
    if (seated) return;
    if (event.button != null && event.button !== 0) return;

    const fieldRect = playfield.getBoundingClientRect();
    const clickerRect = clicker.getBoundingClientRect();
    drag = {
      pointerId: event.pointerId,
      offsetX: event.clientX - clickerRect.left - clickerRect.width / 2,
      offsetY: event.clientY - clickerRect.top - clickerRect.height / 2,
      moved: false,
      originX: event.clientX,
      originY: event.clientY,
    };

    clicker.setPointerCapture?.(event.pointerId);
    clicker.classList.add("is-dragging");
    clicker.setAttribute("aria-grabbed", "true");
    ensureAudio();
  };

  const moveDrag = (event) => {
    if (!drag || drag.pointerId !== event.pointerId) return;

    const dx = event.clientX - drag.originX;
    const dy = event.clientY - drag.originY;
    if (!drag.moved && Math.hypot(dx, dy) > 6) {
      drag.moved = true;
    }

    const fieldRect = playfield.getBoundingClientRect();
    const x = event.clientX - fieldRect.left - drag.offsetX;
    const y = event.clientY - fieldRect.top - drag.offsetY;
    clicker.style.left = `${x}px`;
    clicker.style.top = `${y}px`;
    clicker.style.transform = "translate(-50%, -50%)";

    socket.classList.toggle("is-ready", overlapsSocket(event.clientX, event.clientY));
  };

  const endDrag = (event) => {
    if (!drag || drag.pointerId !== event.pointerId) return;

    const wasMoved = drag.moved;
    const over = overlapsSocket(event.clientX, event.clientY);
    drag = null;

    try {
      clicker.releasePointerCapture?.(event.pointerId);
    } catch {
      /* ignore */
    }

    clicker.classList.remove("is-dragging");
    clicker.setAttribute("aria-grabbed", "false");
    socket.classList.remove("is-ready");

    if (over) {
      suppressClick = true;
      seatClicker();
      return;
    }

    if (wasMoved) {
      suppressClick = true;
      clicker.style.left = "";
      clicker.style.top = "";
      clicker.style.transform = "";
    }
  };

  clicker.addEventListener("pointerdown", startDrag);
  clicker.addEventListener("pointermove", moveDrag);
  clicker.addEventListener("pointerup", endDrag);
  clicker.addEventListener("pointercancel", endDrag);

  /* tap empty clicker near socket = insert shortcut */
  clicker.addEventListener("click", (event) => {
    if (suppressClick) {
      suppressClick = false;
      event.preventDefault();
      return;
    }
    if (!seated) {
      seatClicker();
    }
  });

  /* click when seated — delay single-click so dblclick can remove without counting */
  let armed = false;
  let tapCount = 0;
  let tapTimer = null;

  const clearPendingTap = () => {
    if (tapTimer) {
      window.clearTimeout(tapTimer);
      tapTimer = null;
    }
    tapCount = 0;
  };

  const commitClick = () => {
    if (!seated) return;
    clicker.classList.remove("is-pop");
    void clicker.offsetWidth;
    clicker.classList.add("is-pop");
    spawnRipple();
    bumpCount();
    playClick();
  };

  const onPressStart = (event) => {
    if (!seated) return;
    if (event.button != null && event.button !== 0) return;
    armed = true;
    press();
  };

  const onPressEnd = () => {
    if (!armed) return;
    armed = false;
    socket.classList.remove("is-pressed");
    clicker.classList.remove("is-pressed");
    if (!seated) return;

    tapCount += 1;
    if (tapCount === 1) {
      tapTimer = window.setTimeout(() => {
        tapTimer = null;
        tapCount = 0;
        commitClick();
      }, 280);
      return;
    }

    clearPendingTap();
    unseatClicker();
  };

  const onPressCancel = () => {
    if (!armed) return;
    armed = false;
    socket.classList.remove("is-pressed");
    clicker.classList.remove("is-pressed");
  };

  socket.addEventListener("pointerdown", (event) => {
    if (!seated) return;
    onPressStart(event);
  });
  socket.addEventListener("pointerup", onPressEnd);
  socket.addEventListener("pointercancel", onPressCancel);

  clicker.addEventListener("pointerdown", (event) => {
    if (!seated) return;
    onPressStart(event);
  });
  clicker.addEventListener("pointerup", () => {
    if (!seated) return;
    onPressEnd();
  });

  socket.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      if (!seated) return;
      if (event.repeat) return;
      press();
    }
  });
  socket.addEventListener("keyup", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      if (!seated) return;
      socket.classList.remove("is-pressed");
      clicker.classList.remove("is-pressed");
      commitClick();
    }
  });

  clicker.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      if (event.repeat) return;
      if (!seated) {
        seatClicker();
        return;
      }
      press();
    }
    if ((event.key === "Backspace" || event.key === "Delete") && seated) {
      event.preventDefault();
      clearPendingTap();
      unseatClicker();
    }
  });
  clicker.addEventListener("keyup", (event) => {
    if (event.key !== "Enter" && event.key !== " ") return;
    event.preventDefault();
    if (!seated) return;
    socket.classList.remove("is-pressed");
    clicker.classList.remove("is-pressed");
    commitClick();
  });

  countWrap.classList.add("is-waiting");
})();
