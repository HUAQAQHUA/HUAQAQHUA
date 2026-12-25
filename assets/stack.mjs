// Run `node assets/stack.mjs` to regenerate both standalone images, without network access.
import { readFileSync, writeFileSync } from 'node:fs';

const file = name => new URL(name, import.meta.url);
const groups = [
  ['编程语言', ['Python', 'Java', 'JavaScript', 'TypeScript', 'SQL']],
  ['前端开发', ['Vue', 'HTML5', 'CSS3', 'Vite', 'Element Plus']],
  ['后端开发', ['Node.js', 'Spring Boot', 'FastAPI']],
  ['数据库', ['MySQL', 'Redis', 'SQLite']],
  ['运维与工具', ['Linux', 'Docker', 'Nginx', 'Git', 'GitHub', 'VS Code']],
  ['AI 工具', ['Codex', 'OpenCode', 'Claude', 'DeepSeek']],
];

const ids = { 'Vue': 'vuejs', 'Vite': 'vitejs' };
const key = label => ids[label] || label.replace(/[ .]/g, '').toLowerCase();

function logo(label) {
  const id = key(label);
  const original = readFileSync(file('icons/' + id + '.svg'), 'utf8').trim();
  const box = original.match(/viewBox="([^"]+)"/)[1];
  // Each logo gets its own namespace for local gradient, mask and filter references.
  const content = original.slice(original.indexOf('>') + 1, original.lastIndexOf('</svg>'))
    .replaceAll('id="', 'id="' + id + '-')
    .replaceAll('url(#', 'url(#' + id + '-')
    .replaceAll('href="#', 'href="#' + id + '-');
  return `<symbol id="${id}" viewBox="${box}">${content}</symbol>`;
}

function render(compact) {
  const w = compact ? 324 : 872;
  const pad = compact ? 14 : 20;
  const size = compact ? 20 : 27;
  const rows = [];
  let y = 0;
  const text = (label, x, top, cls) =>
    `<text class="${cls}" x="${x}" y="${top}">${label}</text>`;
  for (const [title, labels] of groups) {
    if (y) rows.push(`<path class="rule" d="M${pad} ${y}H${w-pad}"/>`);
    rows.push(text(title, pad, y + (compact ? 24 : 34), 'section'));
    const cols = compact ? (labels.length === 4 ? 2 : 3) : Math.max(5, labels.length);
    const start = compact ? pad : 124;
    const spacing = compact ? 305 / cols : (w - start) / cols;
    for (const [i, label] of labels.entries()) {
      const x = Math.round(start + (i % cols) * spacing);
      const top = y + (compact ? 37 + Math.floor(i / cols) * 34 : 15);
      const icon = key(label);
      rows.push(`<use href="#${icon}" x="${x}" y="${top}" width="${size}" height="${size}"/>`);
      rows.push(text(label, x + size + (compact ? 5 : 8), top + (compact ? 15 : 19), 'tech'));
    }
    y += compact ? 38 + Math.ceil(labels.length / cols) * 34 : 56;
  }
  const icons = groups.flatMap(([, labels]) => labels.map(logo));
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${y}" viewBox="0 0 ${w} ${y}" role="img">
<title>对愁眠常用和感兴趣的技术</title>
<style>
  text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
  .section{font-size:${compact?14:16}px;fill:#294f7a;font-weight:650}
  .tech{font-size:${compact?13:15}px;fill:#243750;font-weight:500}
  .base{fill:#f5f8fc}.rule{stroke:#dce6f0}
  #springboot{fill:#5caa35}
  #opencode,#linux{fill:#182d45}
  @media(prefers-color-scheme:dark){
    .base{fill:#141e2e}.rule{stroke:#293950}
    .section{fill:#9ccaff}.tech{fill:#ebf2fb}
    #linux,#github g,#opencode{fill:#eff5fb}
    #mysql path{fill:#69bce9}#nginx path{fill:#58c576}
  }
</style>
<defs>
${icons.join('\n')}
</defs>
<rect class="base" width="100%" height="100%" rx="12"/>
${rows.join('\n')}
</svg>
`;
}

for (const compact of [false, true]) {
  writeFileSync(file(compact ? 'stack-mobile.svg' : 'stack.svg'), render(compact));
}
