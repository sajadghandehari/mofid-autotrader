"""Repeats the click on EasyTrader's buy button from inside the page.

The loop runs in the page, so it never waits for Selenium. EasyTrader drops a
click while the previous order is unanswered, yet still adds a dead entry to the
order list for it. So the loop checks every few milliseconds and clicks as soon
as the previous reply has arrived, but never sooner than EasyTrader's own minimum
gap between orders. EasyTrader accepts at most 1000 orders per hour.
"""

INTERVAL_MS = 5           # how often to check whether the next order can be sent
MIN_GAP_MS = 205          # EasyTrader's minimum is 200; the rest is a margin for timer jitter
BURST_SENDS = 800         # sends at full speed, then slow down ...
SLOW_INTERVAL_MS = 20000  # ... to stay below 1000 orders in any hour
HEARTBEAT_MS = 5000      # stop by itself if this app dies or hangs

START_JS = r"""
const cfg = arguments[0];
if (window.__sender) window.__sender.stop('replaced');
const visible = s => [...document.querySelectorAll(s)].find(e => e.getClientRects().length);
const norm = t => (t || '').replace(/ي/g, 'ی').replace(/ك/g, 'ک').replace(/\u200c/g, ' ').replace(/\s+/g, ' ').trim();
const digits = e => e ? e.value.replace(/[^0-9]/g, '') : '';
const items = () => [...document.querySelectorAll('[data-cy^="order-list-item-container-"]')];
const known = new Set(items().map(e => e.dataset.cy));
const s = window.__sender = {
  running: true, started: false, reason: '', clicks: 0, skipped: 0,
  rejected: 0, accepted: 0, filled: 0, error: '', beat: Date.now(), firstClick: 0
};
let timer = 0, poll = 0, badSince = 0, nextAt = 0;

// Watch (never change) the page's own order requests to know when a reply arrives
const net = window.__orderNet = window.__orderNet || {open: 0};
if (!net.hooked) {
  net.hooked = true;
  const proto = XMLHttpRequest.prototype, open = proto.open, submit = proto.send;
  proto.open = function (method, url) {
    this.__isOrder = /^post$/i.test(method) && /\/v2\/order$/.test(String(url).split('?')[0]);
    return open.apply(this, arguments);
  };
  proto.send = function () {
    if (this.__isOrder) {
      net.open++;
      net.clickedAt = 0;
      this.addEventListener('loadend', () => { net.open--; }, {once: true});
    }
    return submit.apply(this, arguments);
  };
}
net.clickedAt = 0;
// A click that led to no request within a second was refused by the page itself
const waiting = () => net.open > 0 || (net.clickedAt && Date.now() - net.clickedAt < 1000);
s.stop = reason => {
  if (!s.running) return;
  s.running = false; s.reason = reason;
  clearTimeout(timer); clearInterval(poll);
};
const review = () => {
  let rejected = 0, accepted = 0, filled = 0;
  for (const e of items()) {
    if (known.has(e.dataset.cy)) continue;
    const bar = e.querySelector('[role="progressbar"]');
    const icon = e.querySelector('[data-cy^="state-notification-"]');
    const state = icon ? icon.dataset.cy.slice('state-notification-'.length) : '';
    if (Number(bar && bar.getAttribute('aria-valuenow')) > 0 || state === 'double-check') filled++;
    else if (state === 'check' && icon.classList.contains('text-green-500')) accepted++;
    else if (state === 'alert') rejected++;
  }
  Object.assign(s, {rejected, accepted, filled});
  if (filled) s.stop('filled');
  else if (accepted >= cfg.maxAccepted) s.stop('accepted');
};
const send = () => {
  if (!s.running) return;
  s.started = true;
  if (waiting() || Date.now() < nextAt) {
    timer = setTimeout(send, cfg.interval);
    return;
  }
  review();
  if (!s.running) return;
  const box = visible('[data-cy="oms-order-form-submit-button-buy"]');
  const button = box && (box.querySelector('button') || box);
  const name = visible('[data-cy="order-form-header-symbol-name"]');
  const same = button && name && norm(name.textContent) === cfg.symbol &&
    digits(visible('[data-cy="order-form-input-quantity"]')) === cfg.quantity &&
    digits(visible('[data-cy="order-form-input-price"]')) === cfg.price;
  if (same && !button.disabled) {
    badSince = 0;
    if (!s.clicks) s.firstClick = Date.now();
    s.clicks++;
    nextAt = Date.now() + (s.clicks < cfg.burst ? cfg.minGap : cfg.slowInterval);
    net.clickedAt = Date.now();
    button.click();
  } else {
    // Never send a form that differs from what the user asked for
    s.skipped++;
    badSince = badSince || Date.now();
    if (Date.now() - badSince > 3000) return s.stop('form-changed');
  }
  timer = setTimeout(send, cfg.interval);
};
poll = setInterval(() => {
  if (Date.now() - s.beat > cfg.heartbeat) return s.stop('app-lost');
  if (s.started) review();
}, 50);
timer = setTimeout(send, Math.max(0, cfg.startAt - Date.now()));
"""

STATUS_JS = r"""
const s = window.__sender;
if (!s) return null;
s.beat = Date.now();
return {running: s.running, started: s.started, reason: s.reason, clicks: s.clicks,
        rejected: s.rejected, accepted: s.accepted, filled: s.filled, firstClick: s.firstClick};
"""

STOP_JS = "if (window.__sender) window.__sender.stop('user');"


def start(driver, symbol, quantity, price, start_at_ms, max_accepted):
    driver.execute_script(START_JS, {
        'symbol': symbol, 'quantity': str(quantity), 'price': str(price),
        'startAt': start_at_ms, 'maxAccepted': max_accepted,
        'interval': INTERVAL_MS, 'minGap': MIN_GAP_MS, 'burst': BURST_SENDS,
        'slowInterval': SLOW_INTERVAL_MS, 'heartbeat': HEARTBEAT_MS,
    })


def status(driver):
    return driver.execute_script(STATUS_JS)


def stop(driver):
    driver.execute_script(STOP_JS)
