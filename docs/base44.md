# Connecting Base44
Set the backend URL in one setting (it must be public HTTPS; a Base44 page
cannot reach your laptop's localhost reliably). Add the Base44 origin to CORS_ORIGINS.

```js
const API = "https://YOUR-BACKEND/api/v1";

async function api(path, { json, form, user } = {}) {
  const headers = {};
  if (user) headers["X-User-Id"] = user;
  if (json) headers["Content-Type"] = "application/json";
  const res = await fetch(API + path, {
    method: json || form ? "POST" : "GET",
    headers,
    body: json ? JSON.stringify(json) : form,
  });
  const body = await res.json();
  if (!body.success) throw body.error;
  return body;
}

// Live translation
const form = new FormData();
form.append("language", "SSL");
form.append("consent", "true"); // only after the user agrees
form.append("file", videoBlob, "clip.webm");
const rec = await api("/recognition/predict", { form });
const out = await api("/translation", {
  json: { language: "SSL", tokens: rec.data.tokens, is_demo: rec.data.is_demo },
});

// Speech in the browser
if (out.data.translation_ar) {
  const u = new SpeechSynthesisUtterance(out.data.translation_ar);
  u.lang = "ar-SA";
  speechSynthesis.speak(u);
}
```

| Page | Calls |
|---|---|
| Live Translation | /languages, /recognition/predict, /translation |
| Academy | /lessons, /progress |
| Practice Studio | /practice/evaluate |
| Dictionary | /dictionary |
| Conversation | /conversations |
| Emergency | /emergency/phrases |

## UI states (drive the SVG/CSS animations)
- loading: draw the living line.
- mode == "demo" or is_demo: always show a visible "وضع تجريبي" badge.
- needs_review: highlight uncertain_tokens and ask the user to repeat.
- model_unavailable: show that recognition is not available; never show a sample result.
- evaluated: only then show a score.
