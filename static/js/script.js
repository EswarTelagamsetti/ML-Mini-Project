document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("predictForm");
  if (!form) return;

  form.addEventListener("submit", (e) => {
    const age = form.age.value.trim();
    if (!age || Number(age) < 10 || Number(age) > 80) {
      alert("Please enter a valid age (10-80).");
      e.preventDefault();
      return;
    }
    // further client-side checks if desired
  });
});
