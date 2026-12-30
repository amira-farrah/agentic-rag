// changes the result of the agent into html
function safe(text) {  // a text from the web can't put its own code in my page
  return String(text).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}
function pdfLink(all, file, page) {  // opens my pdf at the good page
  return `<a class="source" target="_blank" href="/data/${file}#page=${page}">${file} p.${page}</a>`;
}
function webLink(url) {  // shows only the name of the site
  const site = url.split("/")[2].replace("www.", "");
  return `<a class="source" target="_blank" rel="noopener" href="${url}">${site}</a>`;
}
function line(text) {  // the llm writes stars and long dashes, I show normal text
  return safe(text)
    .replace(/\*\*(.+?)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/ +[\u2013\u2014] +/g, ", ")
    .replace(/[\u2010-\u2015]/g, "-")
    .replace(/([\w-]+\.pdf),? p\.? ?(\d+)/g, pdfLink)
    .replace(/https?:\/\/[^\s)\]|*<]+[^\s)\]|*<.,;]/g, webLink);
}
function row(text, tag) {  // one line of a table, like | Douz Est | 60 |
  const cells = text.slice(1, -1).split("|");
  return "<tr>" + cells.map(c => `<${tag}>${line(c.trim())}</${tag}>`).join("") + "</tr>";
}
function answerHtml(text) {  // the llm writes titles with #, lists with - and tables with |
  let html = "";
  let inside = "";  // ul or table when it is open
  for (let t of text.split("\n")) {
    t = t.trim();
    const isList = /^([-*•]|\d+\.)\s/.test(t);
    const kind = isList ? "ul" : t.startsWith("|") ? "table" : "";
    if (kind !== inside) {
      if (inside) html += `</${inside}>`;
      if (kind) html += `<${kind}>`;
    }
    if (isList) html += "<li>" + line(t.replace(/^([-*•]|\d+\.)\s+/, "")) + "</li>";
    else if (/^\|[\s:|-]+\|$/.test(t)) html += "";  // the line of dashes in a table, nothing to show
    else if (kind === "table") html += row(t, inside === "table" ? "td" : "th");
    else if (t.startsWith("#")) html += "<h4>" + line(t.replace(/^#+\s*/, "")) + "</h4>";
    else if (t && t !== "---") html += "<p>" + line(t.replace(/^>\s*/, "")) + "</p>";
    inside = kind;
  }
  return html + (inside ? `</${inside}>` : "");
}
function cardHtml(card) {  // the trust card
  if (!card) return "";
  let kind = "";
  let title = "The sources can't be compared";
  if (card.verdict.toUpperCase().startsWith("AGREE")) { kind = "agree"; title = "The sources agree"; }
  if (card.verdict.toUpperCase().startsWith("DISAGREE")) { kind = "disagree"; title = "The sources disagree"; }
  return `<div class="card ${kind}"><p><strong>${title}</strong></p>
    <p>${line(card.why)}</p>
    <p>Best source: ${line(card.best)}</p>
    <p>Good for Tunisia? ${line(card.tunisia)}</p></div>`;
}
function pathHtml(result) {  // what the agent did, to follow each action
  if (result.blocked) return "<details><summary>Stopped by the guardrail, the LLM was not called</summary></details>";
  let steps = "";
  for (const t of result.trace) {
    const who = t.tool.startsWith("ask_") ? "task for " : "search in ";
    const sources = [...new Set(t.sources)].map(line).join(", ");
    steps += `<li>${who}${NAMES[STOP_OF[t.tool]] || safe(t.tool)}: ${safe(t.status)}
      <code>${safe(t.args.query || t.args.task || "")}</code>${sources} ${safe(t.error || "")}</li>`;
  }
  for (const review of result.reviews) steps += `<li>critic<code>${safe(review)}</code></li>`;
  const tokens = result.tokens_in + result.tokens_out;
  return `<details><summary>${result.seconds} s, ${result.llm_calls} LLM calls, ${tokens} tokens. Show the path</summary><ol>${steps}</ol></details>`;
}
