"""
AI简历优化师 — Web版

使用方法：
    export DEEPSEEK_API_KEY=sk-你的key
    python web_app.py
    # 浏览器打开 http://localhost:5000

依赖：
    pip install flask
"""

import os, sys, json, subprocess
from flask import Flask, request, jsonify, send_file, render_template_string

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(PROJECT_ROOT, 'skill', 'scripts')
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

# ── 前端页面（定义在路由之前）──

HTML = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI简历优化师</title>
<style>
*{margin:0;padding:0;box-sizing:border-box;}
body{font-family:-apple-system,'Segoe UI','PingFang SC',sans-serif;background:#f5f6fa;color:#2d3436;}
.header{background:linear-gradient(135deg,#6c5ce7,#a29bfe);color:#fff;padding:24px 32px;}
.header h1{font-size:22px;}.header p{font-size:13px;opacity:.85;}
.container{max-width:1400px;margin:0 auto;padding:20px;}
.row{display:flex;gap:16px;margin-bottom:16px;}.col{flex:1;}
.card{background:#fff;border-radius:12px;box-shadow:0 2px 8px rgba(0,0,0,.08);padding:16px;}
.card h3{font-size:14px;color:#636e72;margin-bottom:8px;}
textarea{width:100%;height:200px;border:1px solid #e0e0e0;border-radius:8px;padding:12px;font-size:13px;font-family:monospace;resize:vertical;outline:none;}
textarea:focus{border-color:#6c5ce7;}
.upload-area{border:2px dashed #e0e0e0;border-radius:8px;padding:10px;text-align:center;cursor:pointer;font-size:12px;color:#636e72;margin-bottom:8px;}
.upload-area:hover{border-color:#6c5ce7;color:#6c5ce7;}
.upload-area input[type=file]{display:none;}
.actions{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0;justify-content:center;}
.btn{padding:10px 20px;border:none;border-radius:8px;font-size:13px;font-weight:600;cursor:pointer;}
.btn-outline{background:transparent;border:1px solid #6c5ce7;color:#6c5ce7;}
.btn-outline:hover{background:#f0edff;}
.pipeline-btn{background:linear-gradient(135deg,#6c5ce7,#00b894);color:#fff;padding:12px 32px;font-size:15px;border-radius:10px;}
.pipeline-btn:hover{transform:translateY(-2px);box-shadow:0 4px 15px rgba(108,92,231,.3);}
.tabs{display:flex;gap:4px;margin-bottom:12px;background:#f0f0f0;border-radius:8px;padding:4px;flex-wrap:wrap;}
.tab{padding:8px 16px;border:none;border-radius:6px;font-size:12px;cursor:pointer;background:transparent;color:#636e72;}
.tab.active{background:#fff;color:#6c5ce7;font-weight:600;}
.result-area{min-height:300px;max-height:600px;overflow-y:auto;padding:12px;background:#1a1a2e;border-radius:8px;color:#e0e0e0;font-family:monospace;font-size:12px;line-height:1.6;white-space:pre-wrap;}
.loading{text-align:center;padding:40px;color:#636e72;}
.api-key-input{width:300px;border:1px solid rgba(255,255,255,.3);border-radius:6px;padding:6px 12px;font-size:12px;background:rgba(255,255,255,.1);color:#fff;outline:none;}
.api-key-input::placeholder{color:rgba(255,255,255,.5);}
.hidden{display:none!important;}
.status-bar{text-align:center;padding:8px;font-size:12px;color:#636e72;}
.bottom-bar{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;}
@media(max-width:768px){.row{flex-direction:column;}}
</style>
</head>
<body>
<div class="header">
  <div style="display:flex;justify-content:space-between;align-items:center;max-width:1400px;margin:0 auto;flex-wrap:wrap;gap:12px;">
    <div><h1>&#128196; AI简历优化师</h1><p>诊断 &rarr; 匹配 &rarr; STAR改写 &rarr; 重构 &rarr; 导出 &rarr; 建议</p></div>
    <div><input class="api-key-input" id="apiKey" type="password" placeholder="输入 DEEPSEEK_API_KEY"/></div>
  </div>
</div>
<div class="container">
  <div class="row">
    <div class="col">
      <div class="card"><h3>&#128196; 简历</h3>
        <div class="upload-area" onclick="document.getElementById('rf').click()">&#128194; 上传 .txt 文件<input type="file" id="rf" accept=".txt,.md" onchange="loadF(this,'rt')"/></div>
        <textarea id="rt" placeholder="粘贴简历内容…"></textarea>
      </div>
    </div>
    <div class="col">
      <div class="card"><h3>&#127919; 岗位JD</h3>
        <div class="upload-area" onclick="document.getElementById('jf').click()">&#128194; 上传 .txt 文件<input type="file" id="jf" accept=".txt,.md" onchange="loadF(this,'jt')"/></div>
        <textarea id="jt" placeholder="粘贴目标岗位JD…"></textarea>
      </div>
    </div>
  </div>
  <div class="row hidden" id="sr">
    <div class="col">
      <div class="card"><h3>&#9998; 要改写的经历</h3>
        <textarea id="et" placeholder="用大白话描述这段经历…"></textarea>
        <div style="text-align:right;margin-top:8px;"><button class="btn btn-outline" onclick="runStar()">&#9998; 开始改写</button></div>
      </div>
    </div>
  </div>
  <div class="actions">
    <button class="btn btn-outline" onclick="runD()">&#128270; ① 诊断</button>
    <button class="btn btn-outline" onclick="runM()">&#128202; ② 匹配</button>
    <button class="btn btn-outline" onclick="togS()">&#9998; ③ STAR</button>
    <button class="btn pipeline-btn" onclick="runF()">&#9654; 完整六步闭环</button>
  </div>
  <div class="status-bar" id="st">准备就绪</div>
  <div class="card">
    <div class="bottom-bar">
      <div class="tabs">
        <button class="tab active" onclick="swT('d',this)">① 诊断</button>
        <button class="tab" onclick="swT('m',this)">② 匹配</button>
        <button class="tab" onclick="swT('s',this)">③ STAR</button>
        <button class="tab" onclick="swT('r',this)">④ 优化简历</button>
        <button class="tab" onclick="swT('a',this)">⑥ 建议</button>
      </div>
      <button class="btn pipeline-btn" id="dlb" style="display:none;padding:8px 16px;font-size:12px;" onclick="dl()">&#128229; 下载</button>
    </div>
    <div class="result-area" id="res">
      <div style="text-align:center;padding:60px;color:#636e72;font-family:sans-serif;font-size:14px;">
        <div style="font-size:40px;margin-bottom:16px;">&#128196;</div>
        <div>输入简历和JD，点击上方按钮</div>
      </div>
    </div>
  </div>
</div>
<script>
var d={};
function loadF(f,id){var fi=f.files[0];if(!fi)return;var r=new FileReader();r.onload=function(e){document.getElementById(id).value=e.target.result;};r.readAsText(fi);}
function ak(){var k=document.getElementById('apiKey').value.trim();if(!k){alert('请输入API Key');return null;}return k;}
async function ca(url,data){var k=ak();if(!k)return;data.api_key=k;document.getElementById('res').innerHTML='<div class="loading">&#9203; AI分析中…</div>';document.getElementById('st').textContent='&#129302; 处理中…';try{var r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});return await r.json();}catch(e){document.getElementById('res').innerHTML='&#10060; '+e.message;document.getElementById('st').textContent='&#10060; 失败';}}
function runD(){var r=document.getElementById('rt').value.trim();if(!r){alert('请输入简历');return;}ca('/api/diagnosis',{resume:r}).then(function(j){if(j)document.getElementById('res').innerHTML=j.output||j.error||'无输出';document.getElementById('st').textContent='&#9989; 完成';});sa('d');}
function runM(){var r=document.getElementById('rt').value.trim();var j=document.getElementById('jt').value.trim();if(!r||!j){alert('请同时输入简历和JD');return;}ca('/api/match',{resume:r,jd:j}).then(function(j){if(j)document.getElementById('res').innerHTML=j.output||j.error||'无输出';document.getElementById('st').textContent='&#9989; 完成';});sa('m');}
var sv=false;
function togS(){sv=!sv;document.getElementById('sr').classList.toggle('hidden');if(sv)document.getElementById('st').textContent='输入经历描述，点击"开始改写"';}
function runStar(){var e=document.getElementById('et').value.trim();if(!e){alert('请输入经历描述');return;}ca('/api/star',{experience:e}).then(function(j){if(j){document.getElementById('res').innerHTML=j.output||j.error||'无输出';document.getElementById('sr').classList.add('hidden');sv=false;}document.getElementById('st').textContent='&#9989; 完成';});sa('s');}
function runF(){var r=document.getElementById('rt').value.trim();var j=document.getElementById('jt').value.trim();if(!r||!j){alert('请输入简历和JD');return;}var k=ak();if(!k)return;document.getElementById('res').innerHTML='<div class="loading">&#9203; 六步运行中（30-60秒）…</div>';document.getElementById('st').textContent='&#129302; 运行中…';fetch('/api/full-pipeline',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({resume:r,jd:j,api_key:k})}).then(function(r){return r.json();}).then(function(j){if(j.success){d=j;document.getElementById('res').innerHTML='<div style="color:#00b894;">&#9989; 完成！点击下方Tab查看结果</div>';document.getElementById('dlb').style.display='inline-block';document.getElementById('st').textContent='&#9989; 完成';}else{document.getElementById('res').innerHTML='&#10060; 失败';}});sa('d');}
function swT(t,el){document.querySelectorAll('.tab').forEach(function(x){x.classList.remove('active');});if(el)el.classList.add('active');var a=document.getElementById('res');var c='';if(t==='d')c=d.diagnosis_raw||'（无数据）';else if(t==='m')c=d.match_raw||'（无数据）';else if(t==='s')c='（请使用STAR功能单独运行）';else if(t==='r')c=d.optimized_resume||d.rebuild_raw||'（无数据）';else if(t==='a')c=d.advice_raw||'（无数据）';a.innerHTML=c||'无数据';a.scrollTop=0;}
function sa(t){document.querySelectorAll('.tab').forEach(function(x){x.classList.remove('active');if((t==='d'&&x.textContent.includes('诊断'))||(t==='m'&&x.textContent.includes('匹配'))||(t==='s'&&x.textContent.includes('STAR'))||(t==='r'&&x.textContent.includes('优化'))||(t==='a'&&x.textContent.includes('建议')))x.classList.add('active');});}
function dl(){window.open('/api/download','_blank');}
</script>
</body>
</html>
'''

app = Flask(__name__)


def call_script(script_name, args):
    script_path = os.path.join(SCRIPTS_DIR, script_name)
    cmd = [sys.executable, script_path] + args
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=PROJECT_ROOT, env={**os.environ})
    return {"success": result.returncode == 0, "output": result.stdout, "error": result.stderr}


def save_file(content, filename):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    return filepath


@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/api/diagnosis', methods=['POST'])
def api_diagnosis():
    data = request.json
    save_file(data.get('resume', ''), '_temp_resume.txt')
    result = call_script('resume_diagnosis.py', ['--resume', os.path.join(DATA_DIR, '_temp_resume.txt')])
    return jsonify(result)


@app.route('/api/match', methods=['POST'])
def api_match():
    data = request.json
    save_file(data.get('resume', ''), '_temp_resume.txt')
    save_file(data.get('jd', ''), '_temp_jd.txt')
    result = call_script('match_analysis.py', [
        '--resume', os.path.join(DATA_DIR, '_temp_resume.txt'),
        '--jd', os.path.join(DATA_DIR, '_temp_jd.txt')
    ])
    return jsonify(result)


@app.route('/api/star', methods=['POST'])
def api_star():
    data = request.json
    save_file(data.get('experience', ''), '_temp_exp.txt')
    result = call_script('star_rewrite.py', ['--input', os.path.join(DATA_DIR, '_temp_exp.txt')])
    return jsonify(result)


@app.route('/api/full-pipeline', methods=['POST'])
def api_full_pipeline():
    data = request.json
    resume, jd = data.get('resume', ''), data.get('jd', '')
    rf = save_file(resume, '_temp_resume.txt')
    jf = save_file(jd, '_temp_jd.txt')

    call_script('resume_diagnosis.py', ['--resume', rf])
    mr = call_script('match_analysis.py', ['--resume', rf, '--jd', jf])
    rr = call_script('resume_rebuilder.py', ['--resume', rf, '--jd', jf])
    call_script('exporter.py', ['--output', 'web_optimized_resume.md'])
    ar = call_script('advice_generator.py', ['--match-file', os.path.join(DATA_DIR, 'last_match_result.json')])

    opt = ""
    opt_path = os.path.join(DATA_DIR, 'web_optimized_resume.md')
    if os.path.exists(opt_path):
        with open(opt_path, 'r', encoding='utf-8') as f:
            opt = f.read()

    return jsonify({
        "success": True,
        "diagnosis_raw": "",
        "match_raw": mr.get('output', ''),
        "rebuild_raw": rr.get('output', ''),
        "advice_raw": ar.get('output', ''),
        "optimized_resume": opt
    })


@app.route('/api/download')
def api_download():
    fp = os.path.join(DATA_DIR, 'web_optimized_resume.md')
    if os.path.exists(fp):
        return send_file(fp, as_attachment=True, download_name='优化简历.md', mimetype='text/markdown')
    return jsonify({"error": "暂无结果"})


if __name__ == '__main__':
    if not os.environ.get('DEEPSEEK_API_KEY'):
        print("❌ 错误：未设置 DEEPSEEK_API_KEY")
        exit(1)
    try:
        __import__('flask')
    except ImportError:
        print("❌ 需要安装 Flask：pip install flask")
        exit(1)
    print("🚀 AI简历优化师 Web版")
    print("   打开 http://127.0.0.1:5000")
    print("   按 Ctrl+C 停止")
    app.run(debug=False, port=5000, host='0.0.0.0')
