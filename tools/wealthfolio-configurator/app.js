/* SPDX-License-Identifier: AGPL-3.0-only */
'use strict';
const $ = id => document.getElementById(id);
const messages = {
  nl: {
    title:'Wealthfolio configuratie',subtitle:'Home Assistant · 3.14.1 · lokale generator',language:'Taal',settings:'1. Instellingen',method:'Authenticatie',hashMode:'Argon2id-hash (aanbevolen)',plainMode:'Leesbaar wachtwoord',password:'Wachtwoord',show:'Tonen',hide:'Verbergen',length:'Lengte generator',random:'Nieuw wachtwoord',copyPw:'Kopieer wachtwoord',passwordHint:'Bewaar je wachtwoord in je wachtwoordmanager. Minimaal 12 tekens.',origins:'Toegestane browseradressen',originHint:'Vul het werkelijke Wealthfolio-adres in. Meerdere HTTP(S)-origins: kommagescheiden, zonder pad of wildcard. De hostpoort is niet standaard ingeschakeld.',plainWarning:'Let op: de YAML bevat je leesbare wachtwoord. Bewaar dit bestand niet onbeveiligd.',generate:'Maak configuratie',result:'2. Home Assistant waarden',instructions:'Kopieer de waarden naar Configuratie, of plak de YAML via Bewerken in YAML. Laat het ongebruikte wachtwoordveld leeg.',copy:'Kopieer',yaml:'YAML-configuratie',copyYaml:'Kopieer YAML',download:'Download YAML',showYaml:'Toon YAML',hideYaml:'Verberg YAML',privacy:'Alles blijft in dit browservenster. Geen externe verbindingen, analytics of automatische opslag. De hash gebruikt een willekeurige salt, 64 MiB geheugen en drie iteraties.',clear:'Wis alle gegevens',footer:'Wealthfolio HA community-tool · Hash-wasm 4.13.0 (MIT) · Open het bestand lokaal; geen installatie vereist.',working:'Hash wordt berekend…',ready:'Configuratie gereed.',copied:'Gekopieerd naar klembord.',copyFail:'Kopiëren is geblokkeerd. Toon de waarde en kopieer handmatig.',invalidPassword:'Gebruik 12–256 tekens, zonder regelafbrekingen of besturingstekens.',invalidOrigin:'Vul een geldig exact HTTP(S)-adres in, zonder pad, wildcard of ongeldige poort.',failed:'Configuratie mislukt. Controleer of je browser WebAssembly ondersteunt.',cleared:'Alle gegevens gewist.',masked:'Leesbare wachtwoord verborgen. Gebruik Toon YAML om te bekijken.'
  },
  en: {
    title:'Wealthfolio configuration',subtitle:'Home Assistant · 3.14.1 · offline generator',language:'Language',settings:'1. Settings',method:'Authentication',hashMode:'Argon2id hash (recommended)',plainMode:'Plain-text password',password:'Password',show:'Show',hide:'Hide',length:'Generator length',random:'New password',copyPw:'Copy password',passwordHint:'Save your password in your password manager. At least 12 characters.',origins:'Allowed browser addresses',originHint:'Enter the actual Wealthfolio address. Multiple HTTP(S) origins: comma separated, no path or wildcard. The host port is disabled by default.',plainWarning:'Warning: the YAML contains your plain-text password. Do not store it insecurely.',generate:'Create configuration',result:'2. Home Assistant values',instructions:'Copy the values into Configuration, or paste the YAML using Edit in YAML. Leave the unused password field empty.',copy:'Copy',yaml:'YAML configuration',copyYaml:'Copy YAML',download:'Download YAML',showYaml:'Show YAML',hideYaml:'Hide YAML',privacy:'Everything stays in this browser window. No external connections, analytics or automatic storage. The hash uses a random salt, 64 MiB of memory and three iterations.',clear:'Clear all data',footer:'Wealthfolio HA community tool · Hash-wasm 4.13.0 (MIT) · Open the file locally; no installation required.',working:'Calculating hash…',ready:'Configuration ready.',copied:'Copied to clipboard.',copyFail:'Copy blocked. Reveal and copy the value manually.',invalidPassword:'Use 12–256 characters with no line breaks or control characters.',invalidOrigin:'Enter a valid exact HTTP(S) address without a path, wildcard or invalid port.',failed:'Configuration failed. Check whether your browser supports WebAssembly.',cleared:'All data cleared.',masked:'Plain-text password hidden. Use Show YAML to view.'
  }
};
let result = null, epoch = 0, busy = false, yamlVisible = false, statusKey = '';
const mode = () => document.querySelector('input[name=mode]:checked').value;
const t = key => messages[$('language').value][key];
function status(key, error = false) { statusKey = key; $('status').textContent = key ? t(key) : ''; $('status').classList.toggle('error', error); }
function translate() {
  document.documentElement.lang = $('language').value;
  document.querySelectorAll('[data-i]').forEach(el => { el.textContent = t(el.dataset.i); });
  $('show').textContent = t($('pw').type === 'password' ? 'show' : 'hide');
  $('showYaml').textContent = t(yamlVisible ? 'hideYaml' : 'showYaml');
  if (statusKey) $('status').textContent = t(statusKey);
  displayYaml();
}
function displayYaml() {
  $('yaml').value = result ? (result.password && !yamlVisible ? t('masked') : Configurator.yaml(result)) : '';
  $('showYaml').hidden = !result?.password;
  $('showYaml').textContent = t(yamlVisible ? 'hideYaml' : 'showYaml');
}
function invalidate() {
  epoch++; result = null; yamlVisible = false;
  ['outPassword','outHash','outOrigins','yaml'].forEach(id => { $(id).value = ''; });
  document.querySelectorAll('[data-copy],#copyYaml,#download').forEach(el => { el.disabled = true; });
  $('showYaml').hidden = true; $('plainWarning').hidden = mode() !== 'password'; status('');
}
function render() {
  $('outPassword').value = result.password;
  $('outHash').value = result.auth_password_hash;
  $('outOrigins').value = result.cors_allow_origins;
  document.querySelectorAll('[data-copy]').forEach(el => { el.disabled = !$(el.dataset.copy).value; });
  $('copyYaml').disabled = $('download').disabled = false; displayYaml();
}
async function copy(value) {
  if (!value) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error();
    await navigator.clipboard.writeText(value);
    status('copied');
  } catch {
    const helper = document.createElement('textarea');
    helper.value = value; helper.setAttribute('readonly',''); helper.style.position = 'fixed'; helper.style.left = '-9999px';
    document.body.append(helper); helper.select();
    try { if (!document.execCommand('copy')) throw new Error(); status('copied'); }
    catch { status('copyFail', true); }
    finally { helper.value = ''; helper.remove(); }
  }
}
$('language').addEventListener('change', translate);
$('pw').addEventListener('input', invalidate); $('origins').addEventListener('input', invalidate);
document.querySelectorAll('[name=mode]').forEach(el => el.addEventListener('change', invalidate));
$('length').addEventListener('input', () => { $('lengthValue').textContent = $('length').value; });
$('random').addEventListener('click', () => { try { $('pw').value = Configurator.password(Number($('length').value)); invalidate(); } catch { status('failed', true); } });
$('show').addEventListener('click', () => { $('pw').type = $('pw').type === 'password' ? 'text' : 'password'; $('show').textContent = t($('pw').type === 'password' ? 'show' : 'hide'); });
$('copyPw').addEventListener('click', () => copy($('pw').value));
$('generate').addEventListener('click', async () => {
  if (busy) return;
  invalidate(); const token = epoch, value = $('pw').value, method = mode(), origin = $('origins').value;
  try { Configurator.validatePassword(value); } catch { status('invalidPassword', true); return; }
  try { Configurator.origins(origin); } catch { status('invalidOrigin', true); return; }
  busy = true; $('generate').disabled = true; status('working');
  try {
    const hash = method === 'hash' ? await Configurator.hash(value) : '';
    if (token !== epoch) return;
    result = Configurator.config(method, value, hash, origin); render(); status('ready');
  } catch { if (token === epoch) status('failed', true); }
  finally { busy = false; $('generate').disabled = false; }
});
document.querySelectorAll('[data-copy]').forEach(el => el.addEventListener('click', () => copy($(el.dataset.copy).value)));
$('copyYaml').addEventListener('click', () => { if (result) copy(Configurator.yaml(result)); });
$('showYaml').addEventListener('click', () => { yamlVisible = !yamlVisible; displayYaml(); });
$('download').addEventListener('click', () => {
  if (!result) return;
  const url = URL.createObjectURL(new Blob([Configurator.yaml(result)], {type:'application/yaml'}));
  const link = document.createElement('a'); link.href = url; link.download = 'wealthfolio-config.yaml'; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
$('clear').addEventListener('click', () => { $('pw').value = $('origins').value = ''; $('pw').type = 'password'; $('show').textContent = t('show'); invalidate(); status('cleared'); });
translate();
