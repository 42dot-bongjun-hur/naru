export function normalizeSearchText(value) {
  return value.normalize("NFC").toLowerCase();
}

export function findSearchEntries(entries, query) {
  const needle = normalizeSearchText(query.trim());
  if (!needle) return [];
  return entries.filter((entry) =>
    normalizeSearchText(entry.title).includes(needle) ||
    normalizeSearchText(entry.text).includes(needle)
  );
}

export function initializeSearch(root) {
  const form = root.getElementById("search-form");
  const input = root.getElementById("search-query");
  const status = root.getElementById("search-status");
  const results = root.getElementById("search-results");
  let entries;
  try {
    entries = JSON.parse(root.getElementById("search-data").textContent);
    if (!Array.isArray(entries) || !entries.every((entry) =>
      entry && [entry.title, entry.text, entry.url].every((value) => typeof value === "string")
    )) throw new Error("Invalid search data");
  } catch {
    status.textContent = "검색 데이터를 읽을 수 없습니다. 새로고침 후 다시 시도해 주세요.";
    input.disabled = true;
    form.addEventListener("submit", (event) => event.preventDefault());
    return;
  }

  function updateResults() {
    results.replaceChildren();
    if (!input.value.trim()) {
      status.textContent = "검색어를 입력해 주세요.";
      return;
    }
    const matches = findSearchEntries(entries, input.value);
    status.textContent = matches.length ? `${matches.length}개 문서를 찾았습니다.` : "검색 결과가 없습니다.";
    for (const entry of matches) {
      const item = root.createElement("li");
      const link = root.createElement("a");
      link.href = entry.url;
      link.textContent = entry.title;
      item.append(link);
      results.append(item);
    }
  }

  const query = new URLSearchParams(root.location?.search).get("q");
  if (query !== null) input.value = query;

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (root.defaultView) {
      const url = new URL(root.location.href);
      if (input.value.trim()) url.searchParams.set("q", input.value);
      else url.searchParams.delete("q");
      root.defaultView.history.replaceState(null, "", url);
    }
    updateResults();
  });
  input.addEventListener("input", updateResults);
  updateResults();
}

if (typeof document !== "undefined") initializeSearch(document);
