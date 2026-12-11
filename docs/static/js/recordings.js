// The download address of each recording. Paste the Kleinkram links here; a recording without one
// shows that its link is still missing.
const RECORDINGS = {
  "P1": "",
  "P2": "",
  "S7": "",
  "S8": "",
  "S9": "",
  "S10": "",
  "P3": "",
  "S11": "",
  "S12": "",
  "S13": "",
  "S14": "",
  "S15": "",
  "P4": "",
  "P5": "",
  "S16": "",
  "S17": "",
  "S18": "",
  "S19": "",
  "P6": "",
  "S20": "",
  "S21": "",
  "S22": "",
  "S23": "",
  "S24": "",
  "P4-alt": "",
  "S10-alt": "",
  "S11-alt": "",
  "S12-alt": "",
  "S19-alt": "",
  "S24-alt": "",
};

document.querySelectorAll(".recording-link").forEach((link) => {
  const url = RECORDINGS[link.dataset.recording];
  if (url) {
    link.href = url;
  } else {
    link.classList.add("is-missing");
    link.textContent += ", available soon";
  }
});
