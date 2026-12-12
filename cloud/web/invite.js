const arabic = localStorage.getItem('safesite-language') === 'ar';
const status = document.querySelector('#status');
document.documentElement.lang = arabic ? 'ar' : 'en';
document.documentElement.dir = arabic ? 'rtl' : 'ltr';
if (arabic) document.querySelector('#admin').textContent = 'تسجيل دخول المالك';
const token = location.hash.slice(1);
history.replaceState(null, '', location.pathname);
status.textContent = arabic ? 'افتح رابط دعوتك الخاص للمتابعة.' : 'Open your private invitation link to continue.';
if (/^[A-Za-z0-9_-]{43}$/.test(token)) {
  status.textContent = arabic ? 'جارٍ فتح لوحة المعلومات…' : 'Opening the dashboard…';
  fetch('/auth/invite', {method:'POST', headers:{'X-SafeSite-Invite':'1'}, body:token,
    credentials:'same-origin', redirect:'error'}).then(response => {
    if (!response.ok) throw new Error();
    location.replace('/');
  }).catch(() => {
    status.textContent = arabic ? 'تعذر فتح الدعوة. اطلب رابطاً صالحاً من المالك.' : 'Could not open the invitation. Ask the owner for a valid link.';
  });
}
