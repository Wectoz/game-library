// Sends the forms on the game cards (Add, Save, Log, Remove) in the background and swaps in
// the new page content, so the page doesn't reload and stays where you scrolled to.
// Without JavaScript the forms still work the normal way.
document.addEventListener("submit", async (event) => {
  const form = event.target;
  const card = form.closest(".games li");
  if (!card) return;
  event.preventDefault();
  form.querySelector("button").disabled = true;  // no double clicks while it is sent
  try {
    const answer = await fetch(form.action, { method: "POST", body: new FormData(form) });
    const page = new DOMParser().parseFromString(await answer.text(), "text/html");
    document.querySelector("main").replaceWith(page.querySelector("main"));
    // put the keyboard focus back on the same game, if it is still on the page
    document.getElementById(card.id)?.querySelector("summary, select, button")?.focus();
  } catch {
    form.submit();  // if that failed, send it the normal way
  }
});
