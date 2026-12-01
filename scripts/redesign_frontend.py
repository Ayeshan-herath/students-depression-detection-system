"""Apply the local MindScope showcase design."""
from pathlib import Path

root = Path(__file__).resolve().parents[1] / 'frontend'
html = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="MindScope: an interactive student depression prediction research project.">
  <title>MindScope | Prediction Studio</title>
  <link rel="stylesheet" href="/styles.css">
  <script src="/app.js" defer></script>
</head>
<body>
  <svg class="icon-library" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs>
    <symbol id="i-spark" viewBox="0 0 24 24"><path d="m12 3 2.6 6.4L21 12l-6.4 2.6L12 21l-2.6-6.4L3 12l6.4-2.6L12 3Z"/></symbol>
    <symbol id="i-grid" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></symbol>
    <symbol id="i-chart" viewBox="0 0 24 24"><path d="M4 4v16h16M8 15v-4m5 4V7m5 8v-6"/></symbol>
    <symbol id="i-code" viewBox="0 0 24 24"><path d="m8 7-5 5 5 5m8-10 5 5-5 5m-3-13-2 20"/></symbol>
    <symbol id="i-lock" viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 5v2"/></symbol>
    <symbol id="i-user" viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0 1 16 0v2"/></symbol>
    <symbol id="i-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v.1"/></symbol>
    <symbol id="i-copy" viewBox="0 0 24 24"><rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V3H3v13h5"/></symbol>
  </defs></svg>
  <a class="skip-link" href="#main">Skip to workspace</a>
  <aside class="rail" aria-label="Workspace navigation">
    <a href="/" class="brand"><span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32"><path d="M5 22V10l7 9 7-9v12m5-12v12"/></svg></span><span>mindscope<span class="brand-sub">STUDENT WELLBEING LAB</span></span></a>
    <p class="nav-caption">WORKSPACE</p>
    <nav><a class="nav-link active" href="#studio" aria-current="page"><svg><use href="#i-grid"/></svg><span>Prediction studio</span></a><a class="nav-link" href="#methodology"><svg><use href="#i-chart"/></svg><span>Model &amp; methodology</span></a><a class="nav-link" href="https://github.com/Ayeshan-herath/students-depression-detection-system" target="_blank" rel="noopener noreferrer"><svg><use href="#i-code"/></svg><span>Source code</span></a></nav>
    <div class="rail-bottom"><div class="rail-note"><svg><use href="#i-spark"/></svg><strong>Built to explore.<br>Designed to learn.</strong><p>A machine learning project exploring patterns in student wellbeing data.</p></div><div class="rail-footer">Independent research project<span>Python &nbsp; / &nbsp; scikit-learn</span></div></div>
  </aside>
  <div class="app-shell">
    <header class="topbar"><div class="breadcrumb">Workspace<span>/</span><strong>Prediction studio</strong></div><div class="environment">Local demo</div></header>
    <main id="main">
      <section class="intro" id="studio"><div><p class="eyebrow">MACHINE LEARNING, MADE EXPLORABLE</p><h1>A little context.<br>A different perspective.</h1><p class="intro-copy">Explore how a student profile translates into a model prediction.<br class="desktop-break"> An interactive look at the data, with the limitations in view.</p></div><div class="hero-orbit" aria-hidden="true"><svg viewBox="0 0 200 160"><ellipse cx="100" cy="80" rx="82" ry="31" transform="rotate(-35 100 80)"/><ellipse cx="100" cy="80" rx="82" ry="31" transform="rotate(35 100 80)"/><ellipse cx="100" cy="80" rx="74" ry="65"/><circle class="orbit-core" cx="100" cy="80" r="24"/><path class="orbit-wave" d="M84 80h9l5-10 7 21 6-11h7"/><circle class="orbit-point" cx="32" cy="121" r="6"/><circle class="orbit-point light" cx="166" cy="39" r="5"/></svg><span>DATA INTO PERSPECTIVE</span></div></section>
      <section class="project-strip" aria-label="Project overview"><div><span class="metric-icon"><svg><use href="#i-grid"/></svg></span><span><strong>4,464</strong><small>Dataset records</small></span></div><div><span class="metric-icon"><svg><use href="#i-user"/></svg></span><span><strong>11 inputs</strong><small>Profile features</small></span></div><div><span class="metric-icon"><svg><use href="#i-chart"/></svg></span><span><strong>Random forest</strong><small>Selected baseline</small></span></div><div class="research-tag"><svg><use href="#i-info"/></svg><span>Research prototype<br><small>Not a diagnostic tool</small></span></div></section>
      <div class="workspace">
        <section class="card form-card" aria-labelledby="form-title">
          <div class="card-heading"><div class="heading-with-icon"><span class="section-icon"><svg><use href="#i-user"/></svg></span><div><h2 id="form-title">Build a student profile</h2><p>A few details to put the model in context.</p></div></div><button type="button" id="example" class="example-button"><svg><use href="#i-spark"/></svg>Load demo profile</button></div>
          <form id="profile">
            <fieldset><legend>Academic &amp; financial details</legend><div class="fields academic-fields">
              <label>Age<span class="input-wrap"><input name="Age" type="number" min="1" step="1" placeholder="22" inputmode="numeric"><span class="input-unit">years</span></span></label>
              <label>Current semester<input name="Current_semester" type="number" min="0" step="1" placeholder="5" inputmode="numeric"></label>
              <label>CGPA<span class="input-wrap"><input name="CGPA" type="number" min="0" max="4" step="any" placeholder="3.40" inputmode="decimal"><span class="input-unit">/ 4.0</span></span></label>
              <label>Costs excluding study<input name="Cost_without_study" type="number" min="0" step="any" placeholder="9500" aria-describedby="cost-help" inputmode="decimal"></label>
            </div><p class="field-help" id="cost-help">Cost currency and time period are unspecified in the source dataset.</p></fieldset>
            <fieldset class="social-fieldset"><legend>Personal &amp; social context</legend><div class="fields" id="category-fields"></div></fieldset>
            <div class="form-bottom"><p class="completion"><span id="completion-count">0 of 11</span> inputs provided<span>Unknown? Leave it blank.</span></p><div class="actions"><button type="reset" class="reset-button">Reset</button><button type="submit" id="predict" class="primary"><svg><use href="#i-spark"/></svg><span id="predict-text">Generate prediction</span></button></div></div>
            <p id="error" class="error" role="alert" hidden></p>
          </form>
          <div class="form-footnote"><svg><use href="#i-lock"/></svg>Processed locally. Profiles and predictions are not saved.</div>
        </section>
        <aside class="result-column">
          <section class="result-card" aria-labelledby="result-title" aria-live="polite" aria-atomic="true"><div class="result-top"><p class="eyebrow">THE MODEL'S PERSPECTIVE</p><span id="result-status" class="result-status">Awaiting input</span></div><h2 id="result-title">Prediction overview</h2>
            <div id="empty"><div class="empty-visual" aria-hidden="true"><span></span><svg><use href="#i-spark"/></svg></div><h3>Start with a little context.</h3><p>Fill in a profile or load the demo.<br>Your model output will appear here.</p><div class="empty-preview"><span></span><span></span><span></span></div></div>
            <div id="result" hidden><div class="prediction-heading"><div><p class="result-label">Predicted dataset label</p><p id="label" class="prediction"></p></div><span class="result-symbol"><svg><use href="#i-chart"/></svg></span></div><div class="score-heading"><span>Model score for “Yes”</span><strong id="score"></strong></div><div class="score-track" aria-hidden="true"><div id="score-fill"></div></div><div class="score-scale"><span>0</span><span>1.0</span></div><p class="score-note">An uncalibrated model score.<br>Not a clinical probability or severity rating.</p><button id="copy-result" type="button" class="copy-button"><svg><use href="#i-copy"/></svg><span id="copy-text">Copy research result</span></button><div id="warnings" hidden><h3>Input notes</h3><ul id="warning-list"></ul></div></div>
            <div class="result-footer"><svg><use href="#i-info"/></svg><p>A prediction is a starting point for exploration, not a conclusion about someone’s health.</p></div>
          </section>
          <section class="context-card"><span class="context-icon"><svg><use href="#i-info"/></svg></span><div><h3>A model, with boundaries.</h3><p>Both “Yes” and “No” can be incorrect. This prototype cannot establish or rule out depression.</p><a href="#methodology">Understand the approach</a></div></section>
        </aside>
      </div>
      <details class="methodology" id="methodology"><summary><span><svg><use href="#i-chart"/></svg><strong>Behind the prediction</strong><span class="summary-caption">The data, model &amp; validation approach</span></span><span class="expand-label">Explore methodology +</span></summary><div class="method-grid"><article><span class="method-label">THE DATA</span><h3>4,464 student records</h3><p>The model learns from demographic, academic and social fields. Label definitions and collection methods remain unverified. Health condition is excluded pending a possible leakage review.</p></article><article><span class="method-label">THE APPROACH</span><h3>A balanced random forest</h3><p>Selected through five-fold training cross-validation. Imputation and encoding are fitted on training data. The local model is a compatible refit of that selected configuration.</p></article><article><span class="method-label">THE LIMITS</span><h3>Internal research validation</h3><p>Recorded baseline test precision was 45.0% and recall 59.6%, in an earlier package environment. These are not independent validation of the current refit. External evaluation is still needed.</p></article></div></details>
      <footer><span class="footer-brand">mindscope <span>/</span> Student Depression Detection</span><span>Built with curiosity. Presented with context.</span></footer>
    </main>
  </div>
</body>
</html>
'''

css = r'''@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{font-family:'DM Sans','Segoe UI',sans-serif;color:#24263f;background:#f5f6fb;font-size:16px;line-height:1.5;font-synthesis:none;--accent:#6554d9;--line:#e9eaf2;--nav:#191a32}
*{box-sizing:border-box}body{margin:0}button,input,select{font:inherit}button{cursor:pointer}a{color:inherit}svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.65;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}.icon-library{display:none}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #a498f4;outline-offset:4px}[hidden]{display:none!important}.skip-link{position:fixed;top:-80px;left:20px;background:white;z-index:100;padding:12px;border-radius:8px}.skip-link:focus{top:12px}
.rail{width:246px;height:100dvh;position:fixed;inset:0 auto 0 0;background:var(--nav);color:#f7f7ff;padding:34px 20px 22px;display:flex;flex-direction:column;z-index:10}.brand{text-decoration:none;display:flex;align-items:center;gap:10px;font-family:Manrope,'Segoe UI',sans-serif;font-size:24px;font-weight:800;letter-spacing:-1.1px;padding:0 7px}.brand-mark{width:38px;height:38px;display:grid;place-items:center;border-radius:12px;background:#8877f4;color:#fff;box-shadow:0 4px 18px #0002}.brand-mark svg{width:30px;height:30px;stroke-width:2}.brand-sub{display:block;font-family:'DM Sans','Segoe UI',sans-serif;font-size:9px;letter-spacing:1.6px;font-weight:500;color:#b5b2d4;margin-top:1px}.nav-caption{color:#86869f;letter-spacing:1.7px;font-size:11px;font-weight:600;padding:0 14px;margin:49px 0 13px}nav{display:grid;gap:7px}.nav-link{display:flex;align-items:center;gap:10px;text-decoration:none;color:#b9b9cf;padding:14px 11px;border-radius:9px;font-size:13px;font-weight:500;line-height:1.4;transition:background .2s,color .2s}.nav-link svg{width:18px;height:18px}.nav-link.active{background:#343052;color:#d9d1ff;box-shadow:inset 3px 0 #aa96ff}.nav-link:hover{background:#2b2b47;color:white}.rail-bottom{margin-top:auto}.rail-note{background:linear-gradient(145deg,#2c2b49,#22223c);border:1px solid #42405f;border-radius:13px;padding:18px 16px;margin:24px 3px}.rail-note>svg{color:#b6a7ff;margin-bottom:14px;width:23px;height:23px}.rail-note strong{display:block;font-family:Manrope,sans-serif;font-size:17px;line-height:1.6;letter-spacing:-.3px;font-weight:600}.rail-note p{font-size:13px;color:#aaa9c1;line-height:1.8;margin:10px 0 0}.rail-footer{border-top:1px solid #32324b;padding:20px 11px 0;color:#aaa8be;font-size:12px}.rail-footer span{display:block;color:#9393aa;margin-top:7px;font-size:11px;letter-spacing:.6px}
.app-shell{margin-left:246px}.topbar{height:73px;border-bottom:1px solid var(--line);background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 38px}.breadcrumb{font-size:13px;color:#9495a8;display:flex;gap:15px}.breadcrumb strong{font-weight:500;color:#5b5d74}.breadcrumb>span{color:#ccced9}.environment{font-size:12px;color:#77778e;border:1px solid #e5e5ef;padding:5px 10px;border-radius:6px}main{max-width:1440px;margin:auto;padding:34px 38px 0}.intro{display:flex;justify-content:space-between;align-items:center;margin:0 0 26px;gap:20px;scroll-margin-top:24px}.eyebrow{font-size:10px;letter-spacing:1.8px;font-weight:700;color:var(--accent);margin:0 0 13px}.intro h1{font-family:Manrope,'Segoe UI',sans-serif;font-weight:800;font-size:clamp(32px,2.8vw,43px);line-height:1.22;letter-spacing:-1.8px;margin:0 0 14px}.intro-copy{font-size:14px;color:#73758a;line-height:1.8;margin:0}.hero-orbit{width:194px;flex-shrink:0;text-align:center;margin-right:14px}.hero-orbit>svg{width:190px;height:151px;stroke:#d8d1f3;stroke-width:.8}.hero-orbit .orbit-core{fill:#ede9fb;stroke:#d9d1f3}.hero-orbit .orbit-wave{stroke:#8d7ad6;stroke-width:1.9}.hero-orbit .orbit-point{fill:#8673d8;stroke:#f5f6fb;stroke-width:3}.hero-orbit .orbit-point.light{fill:#c6baeb}.hero-orbit>span{font-size:9px;letter-spacing:2px;color:#8a859e}.project-strip{display:grid;grid-template-columns:1fr 1fr 1.25fr 1.1fr;background:white;border:1px solid var(--line);border-radius:12px;padding:19px 0;margin-bottom:25px;box-shadow:0 3px 6px #21234b02}.project-strip>div{display:flex;gap:12px;align-items:center;padding:0 20px;border-right:1px solid #ececf3}.project-strip>div:last-child{border:0}.metric-icon{width:35px;height:35px;border-radius:9px;background:#f2f0fc;display:grid;place-items:center;color:#8a7ac9}.metric-icon svg{width:17px;height:17px}.project-strip strong{font-family:Manrope,sans-serif;display:block;font-weight:800;font-size:16px;letter-spacing:-.4px}.project-strip small{display:block;font-size:11px;color:#7d7e93;margin-top:3px}.research-tag>svg{color:#9d8750;width:17px;height:17px}.research-tag>span{font-size:12px;color:#756c56;font-weight:500}.research-tag small{font-weight:400;color:#938671}
.workspace{display:grid;grid-template-columns:minmax(0,1fr) 325px;gap:23px;align-items:start}.card{background:white;border:1px solid var(--line);border-radius:15px;box-shadow:0 6px 20px #292b5603}.card-heading{display:flex;justify-content:space-between;gap:14px;align-items:center;padding:23px 25px;border-bottom:1px solid #efeff5}.heading-with-icon{display:flex;gap:11px;align-items:center}.section-icon{display:grid;place-items:center;width:36px;height:36px;color:#8d7dd1;background:#f2effc;border-radius:10px}.section-icon svg{width:18px;height:18px}h2{font-family:Manrope,sans-serif;font-weight:800;font-size:17px;letter-spacing:-.5px;margin:0}.card-heading p{font-size:12px;margin:5px 0 0;color:#86879b}.example-button{font-size:12px;font-weight:500;white-space:nowrap;display:flex;align-items:center;gap:6px;padding:9px 10px;background:#faf9ff;border:1px solid #e4def9;border-radius:7px;color:#7967b6;transition:background .2s}.example-button svg{width:14px;height:14px}.example-button:hover{background:#f0ebff}form{padding:23px 25px 0}fieldset{border:0;padding:0;margin:0 0 24px}legend{font-family:Manrope,sans-serif;font-size:14px;font-weight:700;letter-spacing:-.3px;margin-bottom:17px;padding:0}.fields{display:grid;grid-template-columns:1fr 1fr;gap:17px 20px}label{display:flex;flex-direction:column;font-size:13px;font-weight:500;color:#62647b;gap:7px}.input-wrap{position:relative;display:block}.input-wrap input{padding-right:49px}.input-unit{position:absolute;right:12px;top:12px;font-size:11px;color:#9494ab;pointer-events:none}input,select{width:100%;height:43px;border-radius:7px;background:#fcfcfe;border:1px solid #dfe0ec;padding:0 12px;color:#3d3d59;font-size:14px;transition:border-color .2s,box-shadow .2s}input::placeholder{color:#a3a3b8}input:focus,select:focus{border-color:#aa99e7;background:white;box-shadow:0 0 0 3px #a88ce710;outline:0}select{appearance:none;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14'%3E%3Cpath d='m4 5 3 3 3-3' fill='none' stroke='%239594ab' stroke-width='1.4'/%3E%3C/svg%3E");background-position:right 10px center;background-repeat:no-repeat;padding-right:28px}select:has(option:checked[value=""]){color:#9091a7}.field-help{margin:11px 0 0;font-size:11px;color:#8c8c9f;line-height:1.6}.social-fieldset{border-top:1px solid #f0f0f5;padding-top:23px}.social-fieldset legend{float:left;width:100%}#category-fields{clear:both}.form-bottom{border-top:1px solid #efeff5;padding:20px 0;display:flex;align-items:center;justify-content:space-between;gap:10px}.completion{font-size:11px;color:#8f8fa3;margin:0}.completion>span:first-child{color:#68677f;font-weight:600}.completion>span:last-child{display:block;margin-top:4px;font-size:10px;color:#9696ac}.actions{display:flex;align-items:center;gap:14px}button{border-radius:8px}.reset-button{background:none;border:0;padding:8px 2px;color:#878299;font-size:12px}.reset-button:hover{color:#5b4fa4}.primary{display:flex;align-items:center;justify-content:center;gap:8px;background:linear-gradient(100deg,#6f59db,#7f65e4);border:1px solid #7660da;color:white;font-size:13px;font-weight:500;padding:12px 15px;box-shadow:0 4px 8px #6950d426;transition:transform .2s,box-shadow .2s}.primary svg{width:15px;height:15px}.primary:hover{box-shadow:0 6px 15px #6950d438;transform:translateY(-1px)}.primary:disabled{opacity:.6;cursor:wait;transform:none}.form-footnote{padding:12px 20px;background:#fcfcfe;border-top:1px solid #efeff5;border-radius:0 0 15px 15px;display:flex;align-items:center;justify-content:center;gap:7px;font-size:10px;color:#88889f}.form-footnote svg{width:12px;height:12px}.error{font-size:13px;color:#9e3d59;background:#fff3f6;border:1px solid #f2d5de;padding:12px;border-radius:8px;margin:0 0 20px;line-height:1.7}
.result-card{background:radial-gradient(ellipse at 100% 0,#363451 0,transparent 65%),#23233b;color:white;border:1px solid #33334d;border-radius:15px;padding:24px 22px;box-shadow:0 8px 20px #24233a10;position:relative;overflow:hidden}.result-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px}.result-card .eyebrow{font-size:8px;letter-spacing:1.2px;color:#aaa4cc;margin:0}.result-status{font-size:9px;color:#bcb5d3;border:1px solid #54506d;background:#ffffff05;border-radius:5px;padding:4px 6px;white-space:nowrap}.result-card h2{font-size:19px;letter-spacing:-.5px;color:#f3f0ff}#empty{text-align:center;padding:37px 0 28px}.empty-visual{width:91px;height:91px;margin:0 auto 23px;display:grid;place-items:center;position:relative}.empty-visual:before,.empty-visual:after,.empty-visual>span{content:'';position:absolute;inset:0;border-radius:50%;border:1px solid #71648336}.empty-visual:after{inset:12px;border-style:dashed;border-color:#8273ad53;transform:rotate(20deg)}.empty-visual>span{inset:25px;background:linear-gradient(135deg,#55436b,#3b3658);border-color:#80638f65;box-shadow:0 0 35px #a57bc51a}.empty-visual>svg{position:relative;width:23px;height:23px;stroke:#b49ad9;stroke-width:1.2}#empty h3{font-family:Manrope,sans-serif;font-size:16px;font-weight:600;letter-spacing:-.5px;margin:0 0 10px;color:#ded7ed}#empty p{font-size:12px;color:#aaa5bf;line-height:1.9;margin:0}.empty-preview{display:flex;align-items:center;justify-content:center;gap:4px;margin-top:24px}.empty-preview span{width:28px;height:3px;border-radius:3px;background:#464158}.empty-preview span:nth-child(2){background:#6d5a85;width:44px}.result-footer{border-top:1px solid #47415866;padding-top:15px;display:flex;gap:9px;align-items:flex-start}.result-footer svg{width:14px;height:14px;color:#a193b8;margin-top:2px}.result-footer p{font-size:11px;line-height:1.8;color:#aaa3bc;margin:0}.prediction-heading{display:flex;align-items:center;justify-content:space-between;padding:30px 0 18px}.result-label{font-size:12px;color:#b7adc9;margin:0 0 3px}.prediction{font-family:Manrope,sans-serif;font-size:48px;font-weight:600;line-height:1.2;letter-spacing:-1px;margin:0;color:#d3c7f5}.result-symbol{border:1px solid #6d5e8944;background:#63547722;border-radius:12px;display:grid;place-items:center;width:46px;height:46px;color:#b3a2cd}.score-heading{display:flex;justify-content:space-between;align-items:center;font-size:12px;color:#c0b8d2}.score-heading strong{color:#e5ddf5;font-size:20px;font-family:Manrope,sans-serif}.score-track{height:6px;border-radius:8px;background:#ffffff12;margin-top:12px;overflow:hidden}#score-fill{height:100%;width:0;background:linear-gradient(90deg,#9883d5,#b2a0eb);transition:width .6s ease}.score-scale{display:flex;justify-content:space-between;font-size:10px;color:#a297b4;margin-top:6px}.score-note{font-size:11px;color:#b2a7c4;line-height:1.8;margin:15px 0 18px}.copy-button{display:flex;align-items:center;justify-content:center;gap:8px;border:1px solid #6052717d;background:#ffffff03;color:#c2b5d4;width:100%;padding:11px;font-size:12px;margin-bottom:22px}.copy-button:hover{background:#ffffff08}.copy-button svg{width:14px;height:14px}#warnings{border-top:1px solid #ffffff12;padding-top:14px;margin-bottom:18px}#warnings h3{font-size:13px;color:#c6b2d3;margin:0 0 8px}#warning-list{font-size:12px;color:#b9abc6;padding-left:15px;line-height:1.7;margin:0}.context-card{display:flex;gap:11px;background:#f1eff9;border:1px solid #e6e1f3;border-radius:12px;padding:20px 18px;margin-top:18px}.context-icon{color:#9e8dbf;padding-top:3px}.context-icon svg{width:17px;height:17px}.context-card h3{font-family:Manrope,sans-serif;font-size:14px;color:#6f628a;margin:0 0 8px;font-weight:700}.context-card p{font-size:12px;color:#837594;line-height:1.8;margin:0 0 12px}.context-card a{font-size:12px;text-decoration:none;color:#81709f;border-bottom:1px solid #cfc1e0;padding-bottom:2px}
.methodology{margin-top:24px;border:1px solid var(--line);border-radius:11px;background:white;scroll-margin-top:24px}.methodology summary{cursor:pointer;padding:20px 22px;list-style:none;display:flex;align-items:center;justify-content:space-between;gap:16px}.methodology summary::-webkit-details-marker{display:none}.methodology summary>span:first-child{display:flex;align-items:center;gap:10px}.methodology summary svg{width:17px;height:17px;color:#a095c1}.methodology summary strong{font-size:13px;color:#666079;font-weight:600}.summary-caption{font-size:11px;color:#9992aa;margin-left:8px}.expand-label{font-size:11px;color:#8b7ca9;white-space:nowrap}.method-grid{border-top:1px solid var(--line);display:grid;grid-template-columns:repeat(3,1fr);padding:24px;gap:28px}.method-label{font-size:10px;font-weight:600;letter-spacing:1px;color:#9482b7}.method-grid h3{font-size:14px;font-weight:600;margin:10px 0;color:#605776}.method-grid p{font-size:13px;line-height:1.9;color:#81768f;margin:0}footer{display:flex;align-items:center;justify-content:space-between;gap:15px;padding:25px 0;font-size:11px;color:#9690a6}.footer-brand{color:#89809c}.footer-brand>span{margin:0 7px;color:#b9b1c7}
@media(min-width:1500px){.workspace{grid-template-columns:minmax(0,1fr) 355px}.fields{grid-template-columns:repeat(3,1fr)}.academic-fields{grid-template-columns:repeat(4,1fr)}.card-heading{padding:26px 28px}form{padding:26px 28px 0}.result-card{padding:27px}}
@media(max-width:1250px){.rail{width:215px;padding-left:14px;padding-right:14px}.app-shell{margin-left:215px}.brand{font-size:21px;padding:0 4px;gap:8px}.brand-sub{font-size:8px;letter-spacing:1.2px}.nav-link{font-size:12px;gap:9px;padding:13px 10px}.rail-note{padding:15px 12px}.topbar{padding:0 26px}main{padding:28px 26px 0}.workspace{grid-template-columns:minmax(0,1fr) 295px;gap:18px}.card-heading{align-items:flex-start;flex-wrap:wrap;padding:20px}form{padding:21px 20px 0}.result-card{padding:22px 18px}.fields{gap:16px}.project-strip>div{padding:0 14px;gap:9px}.metric-icon{width:29px;height:29px}.project-strip strong{font-size:14px}.project-strip small{font-size:10px}.hero-orbit{width:155px;margin-right:0}.hero-orbit>svg{width:155px;height:130px}.primary{padding:11px 12px;font-size:12px}.actions{gap:10px}.completion{font-size:10px}.completion>span:last-child{font-size:9px}.summary-caption{display:none}}
@media(max-width:1020px){.rail{width:74px;padding:25px 10px}.brand{justify-content:center;padding:0}.brand>span:last-child,.nav-caption,.nav-link>span,.rail-bottom{display:none}.brand-mark{width:36px;height:36px}.rail nav{margin-top:40px;gap:12px}.nav-link{justify-content:center;padding:15px 0}.nav-link svg{width:20px;height:20px}.app-shell{margin-left:74px}.intro h1{font-size:35px}.hero-orbit{width:140px}.hero-orbit>svg{width:140px}.hero-orbit>span{font-size:8px}}
@media(max-width:800px){main{padding:27px 20px 0}.topbar{padding:0 20px;height:62px}.workspace{grid-template-columns:1fr}.card-heading{flex-wrap:nowrap;align-items:center}.result-column{display:grid;grid-template-columns:1.1fr 1fr;align-items:start;gap:18px}.context-card{margin-top:0}.project-strip{grid-template-columns:1fr 1fr;row-gap:20px}.project-strip>div:nth-child(2){border:0}.project-strip>div{padding-left:20px}.intro h1{font-size:34px}.hero-orbit{display:none}.desktop-break{display:none}.method-grid{grid-template-columns:1fr;gap:22px}.form-bottom{padding:20px 0}.primary{font-size:13px}footer{align-items:flex-start;flex-direction:column;gap:6px}}
@media(max-width:550px){.rail{display:none}.app-shell{margin-left:0}.topbar{height:55px}.breadcrumb{font-size:11px;gap:10px}.environment{font-size:10px}main{padding:27px 16px 0}.intro h1{font-size:34px;letter-spacing:-1.5px}.eyebrow{font-size:9px;letter-spacing:1.3px}.intro-copy{font-size:14px}.project-strip{padding:15px 0;row-gap:17px}.project-strip>div{padding:0 12px;gap:8px}.project-strip strong{font-size:14px}.project-strip small{font-size:10px}.research-tag>span{font-size:11px}.metric-icon{width:28px;height:28px}.card-heading{padding:20px;align-items:flex-start;flex-direction:column;gap:15px}.example-button{font-size:13px}form{padding:20px 18px 0}.fields{gap:16px 12px}label{font-size:13px}input,select{font-size:14px;padding-left:10px}select{padding-right:21px;background-position:right 7px center}.form-bottom{flex-direction:column;align-items:stretch;gap:14px}.completion>span:last-child{display:inline;margin-left:8px}.actions{justify-content:flex-end;gap:20px}.primary{flex:1;max-width:250px}.form-footnote{padding:11px 14px;font-size:10px}.result-column{grid-template-columns:1fr}.result-card{padding:25px}.result-card h2{font-size:20px}.result-card .eyebrow{font-size:9px}.result-top{gap:4px}#empty{padding:30px 0}#empty p{font-size:14px}.context-card p{font-size:14px}.context-card h3{font-size:15px}.methodology summary{padding:18px 16px}.methodology summary>span:first-child{gap:8px}.expand-label{font-size:0}.expand-label:after{content:'+';font-size:18px}.method-grid p{font-size:14px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{transition:none!important;scroll-behavior:auto!important}}
'''

js = r'''const categories = {
  Gender: ['Gender', ['Female', 'Male']],
  Family_background: ['Family background', ['Middle class', 'Lower Middle class', 'Rich class']],
  Relationship_status: ['Relationship status', ['Single', 'In a Relationship', 'Complicated']],
  Marital_status: ['Marital status', ['Unmarried', 'Married', 'Separated']],
  Living_style: ['Living arrangement', ['Bachelor', 'Family']],
  friend_circle: ['Friend circle', ['Yes', 'No']],
  Home_division: ['Home division', ['Dhaka', 'Khulna', 'Rajshahi', 'Sylhet', 'Chittagong', 'Rangpur', 'Barisal', 'Mymensingh']]
};
const example = {Age:22, Current_semester:5, CGPA:3.4, Cost_without_study:9500, Gender:'Female', Family_background:'Middle class', Relationship_status:'Single', Marital_status:'Unmarried', Living_style:'Family', friend_circle:'Yes', Home_division:'Dhaka'};
const form = document.querySelector('#profile');
const errorBox = document.querySelector('#error');
const submit = document.querySelector('#predict');
const submitText = document.querySelector('#predict-text');
for (const [name, [title, values]] of Object.entries(categories)) {
  const label = document.createElement('label');
  label.textContent = title;
  const select = document.createElement('select');
  select.name = name;
  select.add(new Option('Select or leave blank', ''));
  for (const value of values) select.add(new Option(value, value));
  label.append(select);
  document.querySelector('#category-fields').append(label);
}
let requestVersion = 0;
let latestResult = null;
function updateCompletion() {
  const count = [...new FormData(form).values()].filter(value => value.trim() !== '').length;
  document.querySelector('#completion-count').textContent = `${count} of 11`;
}
function clearResult() {
  requestVersion++;
  latestResult = null;
  document.querySelector('#result').hidden = true;
  document.querySelector('#empty').hidden = false;
  document.querySelector('#result-status').textContent = 'Awaiting input';
  document.querySelector('#copy-text').textContent = 'Copy research result';
  errorBox.hidden = true;
  updateCompletion();
}
form.addEventListener('input', clearResult);
form.addEventListener('change', clearResult);
form.addEventListener('reset', () => { clearResult(); setTimeout(updateCompletion, 0); });
document.querySelector('#example').addEventListener('click', () => {
  for (const [name, value] of Object.entries(example)) form.elements.namedItem(name).value = value;
  clearResult();
});
document.querySelectorAll('a[href="#methodology"]').forEach(link => link.addEventListener('click', () => {
  document.querySelector('#methodology').open = true;
}));
document.querySelector('#methodology').addEventListener('toggle', event => {
  document.querySelector('.expand-label').textContent = event.currentTarget.open ? 'Close methodology −' : 'Explore methodology +';
});
document.querySelector('#copy-result').addEventListener('click', async () => {
  if (!latestResult) return;
  const text = `MindScope | Research prediction\nDataset label: ${latestResult.predicted_dataset_label}\nUncalibrated model score for Yes: ${(latestResult.model_score_yes * 100).toFixed(1)}%\n${latestResult.notice}\n${latestResult.warnings.join('\n')}`;
  try {
    await navigator.clipboard.writeText(text);
    document.querySelector('#copy-text').textContent = 'Copied with research context';
  } catch {
    document.querySelector('#copy-text').textContent = 'Copy unavailable in this browser';
  }
});
form.addEventListener('submit', async event => {
  event.preventDefault();
  clearResult();
  const version = requestVersion;
  const record = {};
  for (const [name, value] of new FormData(form)) record[name] = value.trim() === '' ? null : value;
  submit.disabled = true;
  submitText.textContent = 'Generating…';
  document.querySelector('#result-status').textContent = 'Processing';
  form.setAttribute('aria-busy', 'true');
  try {
    const response = await fetch('/api/predict', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(record)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Prediction could not be completed.');
    if (version !== requestVersion) return;
    latestResult = data;
    document.querySelector('#label').textContent = data.predicted_dataset_label;
    const percent = (data.model_score_yes * 100).toFixed(1) + '%';
    document.querySelector('#score').textContent = percent;
    document.querySelector('#score-fill').style.width = percent;
    const list = document.querySelector('#warning-list');
    list.replaceChildren();
    for (const warning of data.warnings) {
      const item = document.createElement('li');
      item.textContent = warning;
      list.append(item);
    }
    document.querySelector('#warnings').hidden = data.warnings.length === 0;
    document.querySelector('#empty').hidden = true;
    document.querySelector('#result').hidden = false;
    document.querySelector('#result-status').textContent = 'Complete';
  } catch (error) {
    if (version !== requestVersion) return;
    document.querySelector('#result-status').textContent = 'Awaiting input';
    errorBox.textContent = error instanceof TypeError ? 'Cannot reach the local server. Start it with: python -m frontend.server' : error.message;
    errorBox.hidden = false;
  } finally {
    submit.disabled = false;
    submitText.textContent = 'Generate prediction';
    form.removeAttribute('aria-busy');
  }
});
'''

html = html.replace('class="nav-link active" href="#studio"', 'class="nav-link active" aria-label="Prediction studio" href="#studio"')
html = html.replace('class="nav-link" href="#methodology"', 'class="nav-link" aria-label="Model and methodology" href="#methodology"')
html = html.replace('class="nav-link" href="https://github.com', 'class="nav-link" aria-label="Source code on GitHub" href="https://github.com')
css += '''\n/* Keep keyboard navigation available without leaking into full-page captures. */
.skip-link{top:12px}.skip-link:not(:focus){clip-path:inset(50%);width:1px;height:1px;overflow:hidden;padding:0;white-space:nowrap}
label{font-size:14px}
'''
for name, content in [('index.html', html), ('styles.css', css), ('app.js', js)]:
    (root / name).write_text(content, encoding='utf-8')
print('Updated frontend/index.html, frontend/styles.css, frontend/app.js')
