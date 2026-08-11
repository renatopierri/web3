const checkSession = async () => {
  const response = await fetch("/api/session", { headers: { Accept: "application/json" } });
  if (!response.ok || !(await response.json()).authenticated) window.location.assign("/");
};
window.setInterval(checkSession, 60_000);
