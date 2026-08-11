document.querySelector("#google-login")?.addEventListener("click", (event) => {
  event.currentTarget.textContent = "Redirecionando…";
  event.currentTarget.setAttribute("aria-disabled", "true");
});

