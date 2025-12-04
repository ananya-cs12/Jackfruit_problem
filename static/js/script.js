document.addEventListener("DOMContentLoaded", () => {
  const passwordInput = document.getElementById("password-input");
  const meterBar = document.getElementById("meter-bar");
  const meterLabel = document.getElementById("meter-label");

  if (passwordInput && meterBar && meterLabel) {
    passwordInput.addEventListener("input", () => {
      const pwd = passwordInput.value || "";
      const score = quickClientSideScore(pwd);

      let width = score + "%";
      meterBar.className = "meter-bar"; // reset classes

      if (score < 35) {
        meterBar.classList.add("meter-weak");
        meterLabel.textContent = "live strength: weak 💀";
      } else if (score < 70) {
        meterBar.classList.add("meter-mid");
        meterLabel.textContent = "live strength: mid, could be better 😶";
      } else {
        meterBar.classList.add("meter-strong");
        meterLabel.textContent = "live strength: solid 🔒";
      }

      meterBar.style.width = width;
    });
  }
});


function quickClientSideScore(password) {
  if (!password) return 0;

  let score = 0;

  const length = password.length;
  if (length >= 16) score += 40;
  else if (length >= 12) score += 30;
  else if (length >= 8) score += 20;
  else score += 10;

  if (/[a-z]/.test(password)) score += 10;
  if (/[A-Z]/.test(password)) score += 10;
  if (/\d/.test(password)) score += 10;
  if (/[^A-Za-z0-9]/.test(password)) score += 10;

  if (score > 100) score = 100;
  return score;
}
