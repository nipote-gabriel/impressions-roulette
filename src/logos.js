const fs = require('fs');
const ico = require('./node_modules/@iconify-json/logos/icons.json');
const si = require('./node_modules/simple-icons/data/simple-icons.json');
const siArr = Array.isArray(si) ? si : si.icons;
const siSlug = (t) => t.toLowerCase().replace(/\+/g,'plus').replace(/\./g,'dot').replace(/&/g,'and').normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9]/g,'');
const siByTitle = new Map(siArr.map(i => [i.title.toLowerCase(), i]));
const siBySlug = new Map(siArr.map(i => [i.slug || siSlug(i.title), i]));
const lines = fs.readFileSync('companies.txt','utf8').split('\n').filter(l => l && !l.startsWith('#'));
const OVERRIDE = {
  'United':'unitedairlines','Southwest':'southwestairlines','Aldi':'aldisud',
  'xAI':'x-ai','Strategy':'microstrategy','Solana Labs':'solana','Virgin Galactic':'virgin','ChatGPT':'openai-icon','Microsoft Excel':'microsoft-icon','Microsoft PowerPoint':'microsoft-icon','Microsoft Outlook':'microsoft-icon','Google Glass':'google-icon','Google Pixel':'google-icon','HBO Max':'hbo','Riot Games':'riot','Kraken':'kraken','Yahoo':'yahoo','Cash App':'cashapp','Anthropic':'anthropic-icon','Perplexity':'perplexity-icon','DeepSeek':'deepseek-icon','Tesla Optimus':'tesla','Amazon Flex':'aws','Starlink':'spacex','Siri':'apple','Alexa':'amazonalexa','Meta Quest':'meta-icon','Uber Eats':'ubereats','NYT Games':'newyorktimes','Chess.com':'chessdotcom','Electronic Arts':'ea',
  'Amazon Web Services':'aws','Microsoft Teams':'microsoft-teams','Google Workspace':'google-workspace','Visual Studio Code':'visual-studio-code',
  'Monday.com':'monday-icon','Google Cloud':'google-cloud','Meta':'meta-icon','X':'x','Power BI':'microsoft-power-bi','Microsoft Excel':'microsoft-excel',
  'Microsoft PowerPoint':'microsoft-powerpoint','Microsoft Outlook':'microsoft-outlook','OneDrive':'microsoft-onedrive','Google Drive':'google-drive','Google Meet':'google-meet',
  'Internet Explorer':'internetexplorer','Dropbox Sign':'dropbox','Slack Huddles':'slack-icon','Zoom Phone':'zoom-icon','Spotify Wrapped':'spotify-icon','Nvidia GeForce':'nvidia',
  'Twitch Prime':'twitch','Meta Quest':'meta-icon','Grammarly Business':'grammarly','Cloudflare Zero Trust':'cloudflare-icon','Amazon':'amazon','Uber Eats':'ubereats',
  'Google+':'google-plus','Firebase':'firebase','Apple TV+':'appletv','Disney+':'disneyplus','HBO Max':'hbo','Paramount+':'paramountplus','Toast Tab':'toast',
  'Microsoft Dynamics 365':'dynamics365','Jira':'jira','Hims & Hers':'hims','AT&T':'atandt','Weights & Biases':'weightsandbiases','Fly.io':'flydotio','Apollo.io':'apollo',
  'dbt Labs':'dbt-icon','Grafana Labs':'grafana','Bill.com':'bill','Booking.com':'bookingdotcom','Otter.ai':'otter','Fireflies.ai':'fireflies','Character.AI':'characterai','Copy.ai':'copyai',
  'Hugging Face':'hugging-face-icon','Mistral AI':'mistral-ai-icon','Red Hat':'redhat-icon','Epic Games':'epic-games','Riot Games':'riot','Electronic Arts':'ea',
  'Palo Alto Networks':'paloaltonetworks','Western Digital':'westerndigital','Boston Dynamics':'bostondynamics','Raspberry Pi':'raspberry-pi','Stack Overflow':'stackoverflow-icon',
};
function iconifySvg(key) {
  let ic = ico.icons[key], name = key;
  if (!ic && ico.aliases && ico.aliases[key]) { name = ico.aliases[key].parent; ic = ico.icons[name]; }
  if (!ic) return null;
  const w = ic.width || ico.width || 16, h = ic.height || ico.height || 16, l = ic.left || 0, t = ic.top || 0;
  return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="${l} ${t} ${w} ${h}" width="${Math.round(256*w/Math.max(w,h))}" height="${Math.round(256*h/Math.max(w,h))}">${ic.body}</svg>`;
}
function siSvg(icon) {
  const p = `node_modules/simple-icons/icons/${icon.slug || siSlug(icon.title)}.svg`;
  if (!fs.existsSync(p)) return null;
  const hex = (icon.hex || '000000').toUpperCase();
  const fill = ['FFFFFF','FFFFFE'].includes(hex) ? '000000' : hex;
  return fs.readFileSync(p,'utf8').replace('<svg ', `<svg width="256" height="256" fill="#${fill}" `).replace(/<title>.*?<\/title>/,'');
}
const kebab = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/&/g,'and').replace(/\+/g,'plus').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const out = [], logos = {}; let hit = 0, from = {ico:0, si:0};
for (const line of lines) {
  const [name, product, cat, desc] = line.split('|');
  let svg = null, hex = null;
  const tries = [];
  if (OVERRIDE[name]) tries.push(OVERRIDE[name]);
  const k = kebab(name); tries.push(k + '-icon', k, k.replace(/-/g,'') + '-icon', k.replace(/-/g,''));
  for (const t of tries) { svg = iconifySvg(t); if (svg) { from.ico++; break; } }
  if (!svg) {
    const cand = [siByTitle.get(name.toLowerCase()), OVERRIDE[name] && siBySlug.get(OVERRIDE[name]), siBySlug.get(siSlug(name))].filter(Boolean)[0];
    if (cand) { svg = siSvg(cand); hex = cand.hex; if (svg) from.si++; }
  }
  if (svg && svg.length > 45000) svg = null;
  const id = k;
  if (svg) { logos[id] = svg; hit++; }
  out.push({ id, n: name, p: product, c: cat, d: desc });
}
fs.writeFileSync('companies.json', JSON.stringify(out));
fs.writeFileSync('logos.json', JSON.stringify(logos));
console.log('companies', out.length, 'with logo', hit, from, 'logo bytes', JSON.stringify(logos).length);
console.log('no logo:', out.filter(o => !logos[o.id]).map(o => o.n).join(', '));
