import re, json, sys, pathlib
src = pathlib.Path('docs/index.html').read_text(encoding='utf-8')
out = src

def rep(old, new, count=1):
    global out
    n = out.count(old)
    assert n == count, f'expected {count} got {n} for: {old[:60]}'
    out = out.replace(old, new)

CONSTANT = 'https://github.com/wahdlyallh-cloud/blomeo-apk/releases/latest/download/blomeo.apk'

# 0 button target: always the fixed address, so the page never names a versioned file
rep('href="https://github.com/wahdlyallh-cloud/blomeo-apk/releases/download/v1.0-test.36/blomeo-1.0-test.36-375.apk"',
    'href="%s"' % CONSTANT)

# 1 button id
rep('<a class="dl" href="', '<a class="dl" id="dl" href="')

# 2 meta line
rep('    <span>أندرويد</span><span class="dot">·</span>\n    <span>الإصدار <bdi dir="ltr">1.0-test.36</bdi> · بناء 375 · 11 ميجا</span>',
    '    <span>أندرويد</span><span class="dot ok" hidden>·</span>\n'
    '    <span class="ok" hidden>الإصدار <bdi dir="ltr" data-fill="versionName">—</bdi> · بناء <span data-fill="versionCode">—</span> · <span data-fill="sizeMb">—</span> ميجا</span>\n'
    '    <span class="fallback">أحدث نسخة متاحة</span>')

# 3 step 1
rep('حجمه حوالي 11 ميجا، وبينزل في التنزيلات باسم <code>blomeo-1.0-test.36-375.apk</code>.',
    'حجمه حوالي <span data-fill="sizeMb">11</span> ميجا، وبينزل في التنزيلات باسم <code data-fill="fileName">blomeo.apk</code>.')

# 4 failures size
rep('<b>مساحة مش كافية:</b> الملف حوالي 11 ميجا،',
    '<b>مساحة مش كافية:</b> الملف حوالي <span data-fill="sizeMb">11</span> ميجا،')

# 5 hash block
rep('      <div class="hash">f135cccc7dc1be67108cef4e2be8de7f3406ccd12b4d38643657817d5991bcf7</div>',
    '      <div class="hash ok" hidden data-fill="sha256">—</div>\n'
    '      <p class="fallback">مقدرناش نقرا بيانات النسخة من الصفحة دلوقتي، فمش هنكتب بصمة يمكن تكون قديمة. بصمة الملف اللي بينزّل موجودة في <a href="https://github.com/wahdlyallh-cloud/blomeo-apk/releases/latest">صفحة الإصدارات</a>.</p>')

# 6 commands filename
rep('<code>certutil -hashfile blomeo-1.0-test.36-375.apk SHA256</code>',
    '<code>certutil -hashfile <span data-fill="fileName">blomeo.apk</span> SHA256</code>')
rep('<code>shasum -a 256 blomeo-1.0-test.36-375.apk</code>',
    '<code>shasum -a 256 <span data-fill="fileName">blomeo.apk</span></code>')
rep('<code>sha256sum blomeo-1.0-test.36-375.apk</code>',
    '<code>sha256sum <span data-fill="fileName">blomeo.apk</span></code>')

# 7 build number in verify panel
rep('لازم يطابق اللي مكتوب فوق (بناء 375).',
    'لازم يطابق اللي مكتوب فوق (بناء <span data-fill="versionCode">375</span>).')

# 8 script
script = '''
  <script>
  (function () {
    var CONSTANT = 'https://github.com/wahdlyallh-cloud/blomeo-apk/releases/latest/download/blomeo.apk';
    var params = new URLSearchParams(location.search);
    var src = params.get('manifest') || document.documentElement.getAttribute('data-manifest') || 'blomeo.json';
    function state(v) { document.documentElement.setAttribute('data-manifest-state', v); }
    function noNumbers() {
      document.querySelectorAll('.fallback').forEach(function (e) { e.hidden = false; });
      document.querySelectorAll('.ok').forEach(function (e) { e.hidden = true; });
      state('failed');
    }
    fetch(src, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (m) {
        ['versionName', 'versionCode', 'sizeBytes', 'sha256', 'apkUrl'].forEach(function (k) {
          if (m[k] === undefined || m[k] === null || m[k] === '') throw new Error('missing ' + k);
        });
        if (!/^[0-9a-fA-F]{64}$/.test(String(m.sha256))) throw new Error('bad sha256');
        if (!/^https:\/\//.test(String(m.apkUrl))) throw new Error('bad apkUrl');
        if (!(Number(m.sizeBytes) > 0)) throw new Error('bad size');
        var target = m.constantApkUrl ? String(m.constantApkUrl) : String(m.apkUrl);
        if (m.constantApkUrl && m.constantApkUrl !== CONSTANT) throw new Error('manifest names another constant address');
        if (!m.constantApkUrl && m.apkUrl !== CONSTANT) throw new Error('manifest describes another file');
        if (target !== CONSTANT) throw new Error('button target mismatch');
        var name = decodeURIComponent(String(m.apkUrl).split('/').pop().split('?')[0]);
        var vals = {
          versionName: String(m.versionName),
          versionCode: String(m.versionCode),
          sizeMb: String(Math.round(Number(m.sizeBytes) / 1048576)),
          sha256: String(m.sha256).toLowerCase(),
          fileName: name || 'blomeo.apk'
        };
        document.querySelectorAll('[data-fill]').forEach(function (e) {
          var v = vals[e.getAttribute('data-fill')];
          if (v !== undefined) e.textContent = v;
        });
        var dl = document.getElementById('dl');
        if (dl) dl.setAttribute('href', target);
        document.querySelectorAll('.ok').forEach(function (e) { e.hidden = false; });
        document.querySelectorAll('.fallback').forEach(function (e) { e.hidden = true; });
        state('ok');
      })
      .catch(noNumbers);
  })();
  </script>
</body>'''
rep('</body>', script.lstrip('\n'))

# preview-specific: default manifest for the test page
out = out.replace('<html lang="ar" dir="rtl">', '<html lang="ar" dir="rtl" data-manifest="manifest-test.json">', 1)

pathlib.Path('docs/preview.html').write_text(out, encoding='utf-8')
print('wrote docs/preview.html', len(out))
