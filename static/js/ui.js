document.addEventListener("DOMContentLoaded", () => {

  /* ================= REVEAL ANIMATIONS ================= */

  const reveals = document.querySelectorAll(".reveal");
  reveals.forEach((el, i) => {
    setTimeout(() => {
      el.classList.add("active");
    }, i * 180);
  });


  /* ================= SOFT GLOW EFFECT ================= */

  document.querySelectorAll(".glass").forEach(card => {
    card.addEventListener("mousemove", () => {
      card.style.boxShadow = "0 0 30px rgba(0,170,255,0.6)";
    });
    card.addEventListener("mouseleave", () => {
      card.style.boxShadow = "0 0 25px rgba(0,153,255,0.25)";
    });
  });


  /* ================= TITLE GLOW ================= */

  document.querySelectorAll(".title").forEach(t => {
    setInterval(() => {
      t.style.textShadow = `0 0 ${8 + Math.random()*10}px rgba(0,200,255,0.8)`;
    }, 800);
  });

});


/* ================= LOADING HANDLER ================= */

function startLoading() {
  const btn = document.getElementById("analyzeBtn");
  const loader = document.getElementById("loader");

  if (btn && loader) {
    btn.style.display = "none";
    loader.classList.remove("hidden");
  }
}
/* -------- Fault bar animation -------- */

window.addEventListener("load", () => {
  document.querySelectorAll(".fault-bar-fill").forEach(bar => {
    const percent = bar.getAttribute("data-percent");
    setTimeout(() => {
      bar.style.width = percent + "%";
    }, 600);
  });

  const confidence = document.querySelector(".confidence-fill");
  if (confidence) {
    setTimeout(() => {
      confidence.style.width = confidence.style.width;
    }, 800);
  }
});
