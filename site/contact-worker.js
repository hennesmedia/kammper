// Contact form for the website, as a small Cloudflare Worker. NOT DEPLOYED and NOT TESTED LIVE. It needs the designer's go-ahead first.
// Setup: turn on Email Routing for the domain and confirm the inbox there, add a send_email binding named MAIL,
// then set SITE (the website address), FROM (an address on the domain) and the secret TO (the inbox).
// The inbox address lives only in that secret, never in this file or on the website.
import { EmailMessage } from 'cloudflare:email';

const ABOUT = { plans: 'Question about the plans', license: 'Licensing the design', buy: 'Buying the design', other: 'Something else' };
const line = (v, n) => String(v ?? '').replace(/[\r\n]+/g, ' ').trim().slice(0, n);
const b64 = (s) => btoa(Array.from(new TextEncoder().encode(s), (c) => String.fromCharCode(c)).join('')).replace(/.{76}/g, '$&\r\n');

export default {
  async fetch(req, env) {
    const h = { 'Access-Control-Allow-Origin': env.SITE, 'Access-Control-Allow-Headers': 'Content-Type', Vary: 'Origin' };
    if (req.method === 'OPTIONS') return new Response(null, { headers: h });
    if (req.method !== 'POST' || req.headers.get('Origin') !== env.SITE) return new Response('No', { status: 403, headers: h });
    let d;
    try { d = await req.json(); } catch { return new Response('Bad form', { status: 400, headers: h }); }
    if (!d || typeof d !== 'object') return new Response('Bad form', { status: 400, headers: h });
    if (d.website) return new Response('ok', { headers: h }); // only robots fill this in
    const name = line(d.name, 100), email = line(d.email, 200), company = line(d.company, 150), text = String(d.message ?? '').trim().slice(0, 4000);
    if (!name || !text || !/^[^\s@<>"]+@[^\s@<>"]+\.[^\s@<>"]+$/.test(email)) return new Response('Bad form', { status: 400, headers: h });
    const about = ABOUT[d.about] ?? ABOUT.other;
    const raw = [`From: Kammper website <${env.FROM}>`, `To: <${env.TO}>`, `Reply-To: <${email}>`, `Subject: Kammper: ${about}`,
      `Message-ID: <${crypto.randomUUID()}@${env.FROM.split('@')[1]}>`, `Date: ${new Date().toUTCString()}`, 'MIME-Version: 1.0',
      'Content-Type: text/plain; charset=utf-8', 'Content-Transfer-Encoding: base64', '',
      b64(`${about}\n\nName: ${name}\nEmail: ${email}\nCompany: ${company || 'none given'}\n\n${text}\n`)].join('\r\n');
    try { await env.MAIL.send(new EmailMessage(env.FROM, env.TO, raw)); } catch { return new Response('Not sent', { status: 502, headers: h }); }
    return new Response('ok', { headers: h });
  },
};
