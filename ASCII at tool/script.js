const outputEl = document.getElementById('asciiOutput');

document.getElementById('convertBtn').onclick = async () => {
  const file = document.getElementById('upload').files[0];
  const text = document.getElementById('textInput').value;

  const formData = new FormData();
  if (file) formData.append('file', file);
  if (text) formData.append('text', text);

  const res = await fetch('/convert', {method: 'POST', body: formData});
  const ascii = await res.text();
  outputEl.textContent = ascii;
};

// download current ASCII as .txt
document.getElementById('downloadBtn').onclick = () => {
  const blob = new Blob([outputEl.textContent], {type: 'text/plain'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'ascii_output.txt';
  a.click();
};
