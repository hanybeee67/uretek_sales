import os
import math
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# [우레텍 한국 실적 데이터베이스 모델링]
URETEK_RECORDS = [
    {"id": 1, "sector": "FACTORY", "name": "POSCO 광양제철 침하바닥 복원공사", "client": "서희건설㈜", "desc": "공장 바닥 복원 및 지반 강화 (공동 충진)"},
    {"id": 15, "sector": "BUILDING", "name": "고대 안암병원 건물 증축 예정 지반 보강 공사", "client": "㈜보미", "desc": "건물 증축 하중을 위한 기둥 기초 정밀 언더피닝"},
    {"id": 25, "sector": "HIGHWAY", "name": "조치원 철도 철로 지반 보강공사", "client": "한국철도공사", "desc": "철로 궤도 자갈/실트 지반 침하 복원 및 강화"},
    {"id": 27, "sector": "AIRPORT", "name": "김포공항 계류장 침하바닥 복원 1차공사", "client": "대우건설㈜", "desc": "공항 주기장 및 계류장 고하중 침하 바닥 복원"},
    {"id": 45, "sector": "HIGHWAY", "name": "오산톨게이트 침하도로 복원공사", "client": "한국도로공사", "desc": "톨게이트 아스팔트 및 콘크리트 포장층 하부 복원"},
    {"id": 54, "sector": "BUILDING", "name": "역삼동 양지빌딩 증축(5층->10층) 지반 보강", "client": "㈜토문건설", "desc": "건물 중량 증가에 따른 사전 지내력 보강 공사"},
    {"id": 100, "sector": "FACTORY", "name": "익산 만도기계 공장 침하 바닥 복원", "client": "㈜만도", "desc": "정밀 제조 기계 및 프레스 하부 파워파일/베네필 복원 공사"},
    {"id": 156, "sector": "BUILDING", "name": "수원 삼성전자 서문 경비건물 지반보강", "client": "제일모직", "desc": "보안 통제 시설물 주변 지반 강화 및 구조물 정밀 리프팅"},
    {"id": 183, "sector": "FACTORY", "name": "진천 해마로푸드 서비스 물류창고 바닥 복원", "client": "두성중공업㈜", "desc": "물류창고 고하중 랙 바닥 단차 제거 및 지반 보강 (Drawn 인젝션)"},
    {"id": 232, "sector": "AIRPORT", "name": "공군 제20전투비행단 활주로 보수 복원공사", "client": "공군 제20전투비행단", "desc": "전투기 활주로 콘크리트 슬래브 지반침하 정밀 복원"}
]

# [PC & 모바일 공용 메인 반응형 인터페이스 HTML]
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>우레텍 공법 | 무굴착 지반 침하 복원 & 지반보강 공법</title>
    <meta name="description" content="이탈리아 파도바 대학교, 네덜란드 델프트 공과대학교가 검증한 팽창성 폴리머 심층주입공법, 우레텍 공법. 굴착 없이 침하된 기초를 복원하고 연약지반을 사전에 보강합니다.">
    <link rel="stylesheet" as="style" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.css">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css">
    <style>
        :root{
            --navy:#0b2545; --navy-2:#123a68; --navy-deep:#071a30;
            --orange:#ef5b25; --orange-dark:#d44d1d; --orange-soft:#fff1ea;
            --ink:#16212e; --muted:#5b6b7c; --line:#e7ebf1; --bg:#f5f7fa;
            --ok:#1a8a5f;
        }
        *{box-sizing:border-box;}
        html{scroll-behavior:smooth;}
        body{background:var(--bg); font-family:'Pretendard',-apple-system,BlinkMacSystemFont,'Malgun Gothic',sans-serif; color:var(--ink); line-height:1.6;}
        .eyebrow{letter-spacing:.14em; text-transform:uppercase; font-size:.75rem; font-weight:700; color:var(--orange);}
        h1,h2,h3,h4{font-weight:800; letter-spacing:-0.02em;}
        .section{padding:88px 0;}
        .section-head{max-width:640px; margin-bottom:48px;}
        .section-head.center{max-width:680px; margin-left:auto; margin-right:auto; text-align:center;}
        .muted{color:var(--muted);}

        /* NAV */
        .navbar-uretek{background:rgba(11,37,69,.96); backdrop-filter:blur(6px); position:sticky; top:0; z-index:1000;}
        .navbar-uretek .brand-mark{display:flex; align-items:center; gap:10px; color:#fff; font-weight:800; font-size:1.15rem;}
        .navbar-uretek .brand-mark .dot{width:10px;height:10px;border-radius:3px;background:var(--orange);}
        .nav-link-u{color:rgba(255,255,255,.78)!important; font-weight:600; font-size:.92rem; padding:.5rem .9rem!important;}
        .nav-link-u:hover{color:#fff!important;}
        .btn-cta{background:var(--orange); color:#fff; font-weight:700; border-radius:999px; padding:.55rem 1.3rem; border:none; white-space:nowrap;}
        .btn-cta:hover{background:var(--orange-dark); color:#fff;}
        .btn-ghost-light{border:1px solid rgba(255,255,255,.35); color:#fff; border-radius:999px; padding:.55rem 1.3rem; font-weight:600; background:transparent;}
        .btn-ghost-light:hover{background:rgba(255,255,255,.1); color:#fff;}

        /* HERO */
        .hero{background:radial-gradient(1100px 520px at 85% -10%, #163f74 0%, var(--navy) 45%, var(--navy-deep) 100%); color:#fff; padding:96px 0 72px;}
        .hero h1{font-size:clamp(2.1rem, 4vw, 3.1rem); line-height:1.22;}
        .hero .lead{color:rgba(255,255,255,.82); font-size:1.12rem; max-width:560px;}
        .hero-chip-row{display:flex; flex-wrap:wrap; gap:10px; margin-top:28px;}
        .hero-chip{background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.16); border-radius:999px; padding:.4rem .9rem; font-size:.82rem; font-weight:600; color:#fff;}
        .hero-chip i{color:var(--orange); margin-right:6px;}
        .stat-card{background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.14); border-radius:20px; padding:28px; backdrop-filter:blur(10px);}
        .stat-big{font-size:2.6rem; font-weight:800; color:#fff; line-height:1;}
        .stat-big small{font-size:1.1rem; font-weight:700; color:var(--orange);}
        .stat-grid{display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:20px;}
        .stat-mini{background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.1); border-radius:14px; padding:14px 16px;}
        .stat-mini .num{font-size:1.35rem; font-weight:800; color:#fff;}
        .stat-mini .lbl{font-size:.76rem; color:rgba(255,255,255,.65); font-weight:600;}
        .source-tag{display:inline-flex; align-items:center; gap:6px; font-size:.72rem; color:rgba(255,255,255,.55); margin-top:18px;}

        /* WHY / COMPARISON */
        .compare-table{width:100%; min-width:680px; border-collapse:separate; border-spacing:0; background:#fff; border-radius:18px; overflow:hidden; box-shadow:0 10px 30px rgba(15,30,60,.06);}
        .compare-table th, .compare-table td{padding:16px 18px; font-size:.92rem; border-bottom:1px solid var(--line); white-space:normal;}
        .compare-table thead th{background:var(--navy); color:#fff; font-weight:700; font-size:.85rem;}
        .compare-table th:first-child, .compare-table td:first-child{text-align:left; font-weight:700; color:var(--ink); width:22%;}
        .compare-table thead th:first-child{color:#fff;}
        .compare-table td{text-align:center; color:var(--muted);}
        .compare-table td.win{color:var(--ok); font-weight:700; background:#f2fbf7;}
        .compare-table tr:last-child td{border-bottom:none;}
        .compare-table .col-u{color:var(--orange);}
        .table-responsive{-webkit-overflow-scrolling:touch;}

        /* HOW IT WORKS */
        .step-card{background:#fff; border-radius:20px; padding:28px 26px; height:100%; box-shadow:0 8px 24px rgba(15,30,60,.05); border:1px solid var(--line); position:relative;}
        .step-num{position:absolute; top:20px; right:22px; font-size:2.2rem; font-weight:800; color:var(--line);}
        .step-icon{width:52px; height:52px; border-radius:14px; background:var(--orange-soft); color:var(--orange); display:flex; align-items:center; justify-content:center; font-size:1.5rem; margin-bottom:18px;}

        .mech-card{background:#fff; border:1px solid var(--line); border-radius:20px; padding:26px; height:100%;}
        .mech-card .tag{display:inline-block; font-size:.72rem; font-weight:700; padding:.25rem .7rem; border-radius:999px; margin-bottom:10px;}
        .tag-granular{background:#eef4ff; color:#2a5fd8;}
        .tag-cohesive{background:#fdf1e7; color:var(--orange-dark);}

        .diagram-wrap{background:#fff; border:1px solid var(--line); border-radius:22px; padding:20px; box-shadow:0 10px 30px rgba(15,30,60,.06);}

        /* PROOF */
        .proof-card{background:#fff; border-radius:20px; padding:30px; height:100%; border:1px solid var(--line); box-shadow:0 8px 24px rgba(15,30,60,.05);}
        .proof-card .inst{display:flex; align-items:center; gap:12px; margin-bottom:16px;}
        .inst-badge{width:44px; height:44px; border-radius:12px; background:var(--navy); color:#fff; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:1rem; flex-shrink:0;}
        .inst-name{font-weight:800; font-size:.98rem; line-height:1.25;}
        .inst-loc{font-size:.76rem; color:var(--muted); font-weight:600;}
        .proof-stat{display:flex; justify-content:space-between; align-items:baseline; padding:9px 0; border-bottom:1px dashed var(--line); font-size:.88rem;}
        .proof-stat:last-of-type{border-bottom:none;}
        .proof-stat .v{font-weight:800; color:var(--navy);}
        .cite{font-size:.74rem; color:var(--muted); margin-top:14px; padding-top:12px; border-top:1px solid var(--line);}

        /* DIAGNOSIS TOOL */
        .diag-wrap{background:#fff; border-radius:24px; box-shadow:0 20px 60px rgba(15,30,60,.1); overflow:hidden; border:1px solid var(--line);}
        .diag-side{background:linear-gradient(165deg, var(--navy) 0%, var(--navy-deep) 100%); color:#fff; padding:36px 32px;}
        .diag-form{padding:36px 32px;}
        .step-label{font-size:.78rem; font-weight:700; color:var(--orange); letter-spacing:.06em; text-transform:uppercase; margin-bottom:10px;}
        .choice-card{border:2px solid var(--line); border-radius:14px; padding:14px 14px; cursor:pointer; height:100%; transition:.15s; background:#fff;}
        .choice-card:hover{border-color:#c9d3e0;}
        .choice-card.active{border-color:var(--orange); background:var(--orange-soft);}
        .choice-card i{font-size:1.35rem; color:var(--navy);}
        .choice-card.active i{color:var(--orange);}
        .choice-card .ct{font-weight:700; font-size:.9rem; margin-top:6px;}
        .choice-card .cd{font-size:.74rem; color:var(--muted); margin-top:2px;}
        .toggle-row{display:flex; align-items:center; justify-content:space-between; border:2px solid var(--line); border-radius:14px; padding:16px 18px;}
        .form-switch .form-check-input{width:2.6em; height:1.4em;}
        .form-check-input:checked{background-color:var(--orange); border-color:var(--orange);}
        .diag-form .form-control{border:2px solid var(--line); border-radius:10px 0 0 10px; padding:.6rem .8rem; font-weight:600; color:var(--ink);}
        .diag-form .form-control:focus{border-color:var(--orange); box-shadow:none;}
        .diag-form .input-group-text{background:var(--orange-soft); border:2px solid var(--line); border-left:none; border-radius:0 10px 10px 0; color:var(--orange-dark); font-weight:700; font-size:.85rem;}
        .diag-form .form-text{color:var(--muted); font-size:.78rem;}

        .result-metric{background:#f8f9fc; border:1px solid var(--line); border-radius:14px; padding:16px 18px;}
        .result-metric .lbl{font-size:.76rem; color:var(--muted); font-weight:700; margin-bottom:4px;}
        .result-metric .val{font-size:1.2rem; font-weight:800; color:var(--navy);}
        .bar-track{height:8px; background:var(--line); border-radius:99px; margin-top:8px; overflow:hidden;}
        .bar-fill{height:100%; background:linear-gradient(90deg, var(--orange), var(--orange-dark)); border-radius:99px;}

        .note-card{background:#f8f9fc; border-left:4px solid var(--navy); border-radius:8px; padding:14px 16px; font-size:.9rem; margin-bottom:10px; color:var(--ink);}
        .note-card .src{display:block; font-size:.72rem; color:var(--muted); margin-top:6px;}

        .case-item{border:1px solid var(--line); border-radius:14px; padding:16px 18px; margin-bottom:10px; background:#fff;}
        .case-item:hover{border-color:var(--orange);}
        .badge-sector{background:var(--navy); color:#fff; font-size:.7rem; font-weight:700; padding:.3rem .6rem; border-radius:8px;}

        footer.site-footer{background:var(--navy-deep); color:rgba(255,255,255,.7); padding:56px 0 28px; font-size:.88rem;}
        footer.site-footer h6{color:#fff; font-weight:800; margin-bottom:14px;}
        footer.site-footer a{color:rgba(255,255,255,.7); text-decoration:none;}
        footer.site-footer a:hover{color:#fff;}
        .footer-src-list{font-size:.78rem; color:rgba(255,255,255,.5); line-height:1.9;}

        @media (max-width:991px){ .section{padding:56px 0;} .hero{padding:64px 0 48px;} }
    </style>
</head>
<body>

    <!-- NAV -->
    <nav class="navbar navbar-expand-lg navbar-uretek py-2">
        <div class="container">
            <a class="brand-mark" href="#home"><span class="dot"></span>우레텍 공법</a>
            <button class="navbar-toggler border-0 text-white" type="button" data-bs-toggle="collapse" data-bs-target="#navMain">
                <i class="bi bi-list text-white fs-3"></i>
            </button>
            <div class="collapse navbar-collapse" id="navMain">
                <ul class="navbar-nav mx-auto my-2 my-lg-0">
                    <li class="nav-item"><a class="nav-link nav-link-u" href="#why">왜 우레텍인가</a></li>
                    <li class="nav-item"><a class="nav-link nav-link-u" href="#how">공법 원리</a></li>
                    <li class="nav-item"><a class="nav-link nav-link-u" href="#proof">검증 데이터</a></li>
                    <li class="nav-item"><a class="nav-link nav-link-u" href="#diagnosis">시공 실적</a></li>
                </ul>
                <a href="#diagnosis" class="btn btn-cta">무료 현장 진단 시작</a>
            </div>
        </div>
    </nav>

    <!-- HERO -->
    <section class="hero" id="home">
        <div class="container">
            <div class="row align-items-center g-5">
                <div class="col-lg-6">
                    <div class="eyebrow mb-3">무굴착 지반 침하 복원 · 심층주입공법</div>
                    <h1 class="mb-3">지반 침하, <span style="color:var(--orange);">굴착 없이</span><br>하루 만에 되돌립니다</h1>
                    <p class="lead">우레텍 공법은 이탈리아 파도바 대학교(University of Padua)와 네덜란드 델프트 공과대학교(TU Delft)가 실증한 팽창성 폴리머 심층주입공법입니다. 건물 사용을 중단하지 않고, 최대 팽창력 10,000&nbsp;kPa의 힘으로 침하된 기초를 정밀하게 원상복원하거나 연약지반을 사전에 보강합니다.</p>
                    <div class="hero-chip-row">
                        <span class="hero-chip"><i class="bi bi-lightning-charge-fill"></i>당일 시공 · 즉시 하중지지</span>
                        <span class="hero-chip"><i class="bi bi-volume-mute-fill"></i>무진동 · 무소음 · 직경 16mm 미세천공</span>
                        <span class="hero-chip"><i class="bi bi-graph-up"></i>50년 크리프 변형률 1% 미만</span>
                    </div>
                    <div class="d-flex flex-wrap gap-3 mt-4">
                        <a href="#diagnosis" class="btn btn-cta btn-lg">3분 만에 현장 진단 받기 <i class="bi bi-arrow-right ms-1"></i></a>
                        <a href="#how" class="btn btn-ghost-light btn-lg">공법 원리 보기</a>
                    </div>
                </div>
                <div class="col-lg-6">
                    <div class="stat-card">
                        <div class="d-flex justify-content-between align-items-start">
                            <div>
                                <div class="stat-big">10,000<small>&nbsp;kPa</small></div>
                                <div class="text-white-50 mt-1" style="font-size:.85rem;">최대 팽창 압력 (edometric condition)<br>= 약 1,000 ton/㎡</div>
                            </div>
                            <i class="bi bi-arrow-up-circle-fill" style="color:var(--orange); font-size:2rem;"></i>
                        </div>
                        <div class="stat-grid">
                            <div class="stat-mini"><div class="num">150~300<span style="font-size:.7rem;">kg/㎥</span></div><div class="lbl">경화 후 비중 (물보다 3~6배 가벼움)</div></div>
                            <div class="stat-mini"><div class="num">15<span style="font-size:.7rem;">분</span></div><div class="lbl">주입 후 강도 90% 도달 시간</div></div>
                            <div class="stat-mini"><div class="num">10⁻⁸<span style="font-size:.7rem;">m/s</span></div><div class="lbl">투수계수 (점토 수준 차수 성능)</div></div>
                            <div class="stat-mini"><div class="num">1975<span style="font-size:.7rem;">년~</span></div><div class="lbl">최초 시공 이후 50년간 성능 추적</div></div>
                        </div>
                        <div class="source-tag"><i class="bi bi-patch-check-fill"></i>출처: URETEK KOREA 공법 시방서(2024), Uretek Geoplus 기술문서(Padua Univ.), TU Delft van Reenen(2006) 실증연구</div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- WHY -->
    <section class="section" id="why">
        <div class="container">
            <div class="section-head">
                <div class="eyebrow mb-2">WHY URETEK</div>
                <h2>기존 보강공법이 해결하지 못한 3가지 문제</h2>
                <p class="muted mt-2">파일 언더피닝, 그라우팅, 잭업(Jack-up) 공법은 확실하지만 느리고, 소란스럽고, 비쌉니다. 우레텍은 같은 목표를 더 짧은 시간, 더 적은 리스크로 달성합니다.</p>
            </div>
            <div class="table-responsive">
                <table class="compare-table">
                    <thead>
                        <tr>
                            <th>비교 항목</th>
                            <th>파일 언더피닝 / 마이크로파일</th>
                            <th>시멘트 그라우팅</th>
                            <th class="col-u">URETEK 심층주입</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>착공 준비</td>
                            <td>대형 굴착 및 가시설 필요</td>
                            <td>천공 및 배합 플랜트 필요</td>
                            <td class="win">직경 16mm 미세천공, 1.2~2.0m 격자 간격</td>
                        </tr>
                        <tr>
                            <td>시공 중 진동·소음</td>
                            <td>항타/천공 장비로 진동 큼</td>
                            <td>중간</td>
                            <td class="win">무진동 · 무소음</td>
                        </tr>
                        <tr>
                            <td>시설 사용 중단</td>
                            <td>장기간 (수주~수개월)</td>
                            <td>양생 대기 필요</td>
                            <td class="win">최소화 · 시공 중 정상 가동 가능</td>
                        </tr>
                        <tr>
                            <td>하중지지 개시 시점</td>
                            <td>구조체 완성 후</td>
                            <td>수일~수주 양생 후</td>
                            <td class="win">반응 즉시 개시 · 15분 내 강도 90%</td>
                        </tr>
                        <tr>
                            <td>변위 제어</td>
                            <td>사후 확인</td>
                            <td>예측 어려움</td>
                            <td class="win">레이저 센서 실시간 모니터링 (변화 1.0~2.0mm 시 안정화 판단)</td>
                        </tr>
                        <tr>
                            <td>1일 시공 능력(팀당)</td>
                            <td>수 미터 수준</td>
                            <td>현장 조건에 따라 상이</td>
                            <td class="win">준비~경화까지 단 몇 시간 내 완료</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            <div class="text-end mt-2"><span class="text-muted" style="font-size:.76rem;">출처: URETEK KOREA 공법 시방서(2024) 2-2·2-4·2-6항, TU Delft van Reenen(2006) 3.1장</span></div>
        </div>
    </section>

    <!-- HOW IT WORKS -->
    <section class="section" style="background:#fff;" id="how">
        <div class="container">
            <div class="section-head">
                <div class="eyebrow mb-2">HOW IT WORKS</div>
                <h2>3단계로 끝나는 심층주입 공법</h2>
                <p class="muted mt-2">천공 → 주입 → 리프팅. 준비 시간부터 경화까지 단 몇 시간 안에 전 과정이 완료됩니다.</p>
            </div>
            <div class="row g-4 mb-5">
                <div class="col-md-4">
                    <div class="step-card">
                        <div class="step-num">01</div>
                        <div class="step-icon"><i class="bi bi-tools"></i></div>
                        <h5>정밀 천공</h5>
                        <p class="muted mb-0" style="font-size:.9rem;">기초·슬래브에 햄머드릴로 직경 16mm 홀을 천공합니다. 침하복원은 관 삽입 없이 그 구멍에 건 인젝터(Gun Injector)로 즉시 주입하며, 지반보강은 동파이프(Φ12.7mm) 주입관을 삽입해 1.2~2.0m 격자 간격의 깊은 지점까지 시공합니다.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="step-card">
                        <div class="step-num">02</div>
                        <div class="step-icon"><i class="bi bi-droplet-half"></i></div>
                        <h5>팽창성 수지 주입</h5>
                        <p class="muted mb-0" style="font-size:.9rem;">고밀도 폴리우레탄 물질이 주입 수초 이내 반응·팽창을 시작해 15분 이내 강도의 90%까지 양생됩니다. 유체 부피의 최대 20배까지 팽창하며 공극을 채웁니다.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="step-card">
                        <div class="step-num">03</div>
                        <div class="step-icon"><i class="bi bi-rulers"></i></div>
                        <h5>실시간 리프팅 제어</h5>
                        <p class="muted mb-0" style="font-size:.9rem;">구조물에 고정된 레이저 계측기로 상승 변위를 실시간 측정하며, 변화량이 1.0~2.0mm 발생하면 안정화로 판단해 목표 높이까지 주입량을 정밀 제어합니다.</p>
                    </div>
                </div>
            </div>

            <div class="row g-4 align-items-stretch">
                <div class="col-lg-6">
                    <div class="diagram-wrap h-100">
                        <svg viewBox="0 0 560 320" width="100%" role="img" aria-label="수지 확산 및 리프팅 단면 모식도">
                            <rect x="0" y="0" width="560" height="320" fill="#f8f9fc" rx="14"/>
                            <rect x="60" y="40" width="200" height="26" fill="#9aa5b8" rx="3"/>
                            <text x="160" y="34" font-size="12" text-anchor="middle" fill="#5b6b7c" font-weight="700">기초 (Foundation)</text>
                            <rect x="0" y="66" width="560" height="254" fill="#eef1f6"/>
                            <rect x="0" y="150" width="560" height="60" fill="#e3e8f0"/>
                            <text x="290" y="180" font-size="11" fill="#8a95a6">실트질 연약층 (loam / silty-sand)</text>
                            <line x1="120" y1="66" x2="120" y2="230" stroke="#c7cedb" stroke-width="2" stroke-dasharray="3 3"/>
                            <line x1="200" y1="66" x2="200" y2="230" stroke="#c7cedb" stroke-width="2" stroke-dasharray="3 3"/>
                            <ellipse cx="120" cy="110" rx="46" ry="7" fill="var(--orange)"/>
                            <ellipse cx="200" cy="150" rx="52" ry="7" fill="var(--orange)"/>
                            <ellipse cx="120" cy="195" rx="40" ry="7" fill="var(--orange)"/>
                            <path d="M120 66 v150" stroke="var(--navy)" stroke-width="3"/>
                            <path d="M200 66 v130" stroke="var(--navy)" stroke-width="3"/>
                            <circle cx="120" cy="66" r="4" fill="var(--navy)"/>
                            <circle cx="200" cy="66" r="4" fill="var(--navy)"/>
                            <path d="M160 44 l0 -18 m-6 6 l6 -6 l6 6" stroke="var(--orange)" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                            <text x="300" y="105" font-size="11" fill="#5b6b7c">① 수평 팽창</text>
                            <text x="300" y="120" font-size="11" fill="#5b6b7c">→ 수직 균열 생성</text>
                            <text x="300" y="145" font-size="11" fill="#5b6b7c">② 최소저항경로</text>
                            <text x="300" y="160" font-size="11" fill="#5b6b7c">토층 경계면 확산</text>
                            <text x="300" y="200" font-size="11" fill="#5b6b7c">③ 수평응력≥수직응력</text>
                            <text x="300" y="215" font-size="11" fill="#5b6b7c">→ 수평 균열 → 리프팅</text>
                        </svg>
                        <div class="text-muted mt-2" style="font-size:.76rem;">수지는 최소 저항 경로를 따라 서로 다른 토층의 경계면으로 확산되며, 지름 약 1cm의 원반형(disc) 균열을 형성합니다. 수평응력이 수직응력과 같아지는 시점에 수평 균열이 생성되며 이 힘이 구조물을 밀어 올립니다. <span class="fw-semibold">출처: TU Delft, van Reenen(2006) 7장</span></div>
                    </div>
                </div>
                <div class="col-lg-6">
                    <div class="row g-3 h-100">
                        <div class="col-12">
                            <div class="mech-card">
                                <span class="tag tag-granular">사질토 · 자갈층</span>
                                <h6 class="fw-bold">간극 결합형 고형체 (Monolithic Conglomerate)</h6>
                                <p class="muted mb-0" style="font-size:.87rem;">수지가 입자 사이 간극에 침투해 수리학적 결합재로 작용, 즉시 높은 강도의 단일 고형체를 형성합니다.</p>
                            </div>
                        </div>
                        <div class="col-12">
                            <div class="mech-card">
                                <span class="tag tag-cohesive">점성토 · 실트층</span>
                                <h6 class="fw-bold">뿌리형 격자 구조 (Lattice Strands)</h6>
                                <p class="muted mb-0" style="font-size:.87rem;">간극을 침투하는 대신 식물 뿌리와 유사한 조밀한 격자 구조를 형성해 주변 지반을 압축·보강합니다.</p>
                            </div>
                        </div>
                        <div class="col-12">
                            <div class="mech-card" style="background:var(--navy); color:#fff; border:none;">
                                <h6 class="fw-bold mb-2"><i class="bi bi-droplet-fill" style="color:var(--orange);"></i>&nbsp; 지하수위 하부 시공 시</h6>
                                <p class="mb-0" style="font-size:.87rem; color:rgba(255,255,255,.82);">수지 반응열이 지하수로 빠르게 분산되어 팽창력이 다소 감소합니다. 델프트 공과대학교 실증실험에서는 이 경우에도 리프팅 자체는 안정적으로 이뤄지되, 확산면(disc) 두께가 얇아지는 경향을 확인했습니다 — 실시간 변위 모니터링으로 정밀 보정합니다.</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- PROOF -->
    <section class="section" id="proof">
        <div class="container">
            <div class="section-head center mx-auto">
                <div class="eyebrow mb-2">검증된 기술력</div>
                <h2>주장이 아니라, 대학 연구기관의 데이터입니다</h2>
                <p class="muted mt-2">우레텍 공법은 이탈리아 파도바 대학교의 실내 재료시험과 네덜란드 델프트 공과대학교의 실물 규모(Full-scale) 현장 실증 실험을 통해 성능이 공개적으로 검증되었습니다.</p>
            </div>
            <div class="row g-4">
                <div class="col-lg-6">
                    <div class="proof-card">
                        <div class="inst">
                            <div class="inst-badge">UP</div>
                            <div>
                                <div class="inst-name">University of Padua · IMAGE Dept.</div>
                                <div class="inst-loc">이탈리아 · 실내 재료 시험 (Prof. G. Ricceri, Prof. M. Favaretti)</div>
                            </div>
                        </div>
                        <div class="proof-stat"><span>최대 팽창력 (edometric)</span><span class="v">10,000 kPa</span></div>
                        <div class="proof-stat"><span>압축강도 (비중 2.0 kN/㎥ 기준)</span><span class="v">σ = 0.53γ²+0.05γ+0.10 (MPa)</span></div>
                        <div class="proof-stat"><span>탄성계수 E₁% (느슨한 모래와 유사)</span><span class="v">10 ~ 85 MPa</span></div>
                        <div class="proof-stat"><span>투수계수</span><span class="v">10⁻⁸ m/s</span></div>
                        <div class="proof-stat"><span>인장강도 (비중 5.0 kN/㎥ 기준)</span><span class="v">최대 8 MPa</span></div>
                        <div class="cite">UNI 6350-68(압축), UNI 8071(인장), UNI 7031-72(휨) 표준시험 기반, 55개 이상 샘플 검증. <br>출처: Uretek Geoplus Technical Notes, Padua University IMAGE Dept.</div>
                    </div>
                </div>
                <div class="col-lg-6">
                    <div class="proof-card">
                        <div class="inst">
                            <div class="inst-badge">TU</div>
                            <div>
                                <div class="inst-name">TU Delft · Faculty of Civil Engineering</div>
                                <div class="inst-loc">네덜란드 · 실물 규모(Full-scale) 현장 실증 (R. van Reenen, M.Sc. Thesis, 2006)</div>
                            </div>
                        </div>
                        <div class="proof-stat"><span>기초 리프팅 효율 (주입 부피 대비)</span><span class="v">27%</span></div>
                        <div class="proof-stat"><span>전체 융기 효율 (주변 지반 포함)</span><span class="v">최대 100%</span></div>
                        <div class="proof-stat"><span>50년 후 예상 크리프 (100 kPa 하중)</span><span class="v">1% 미만</span></div>
                        <div class="proof-stat"><span>50년 후 예상 크리프 (500 kPa 하중)</span><span class="v">4% 미만</span></div>
                        <div class="proof-stat"><span>지반 강성 변화</span><span class="v">유의미한 변화 없음(안정)</span></div>
                        <div class="cite">3개 실물 테스트베드(장기/단기/기준) 구축, Dynamic Penetrometer Test(DPT, 동적관입시험)·굴착단면분석·크리프시험으로 교차검증. <br>출처: "Uretek Deep Injection Method" M.Sc. Thesis, TU Delft, 2006.</div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- DIAGNOSIS TOOL -->
    <section class="section" id="diagnosis">
        <div class="container">
            <div class="section-head center mx-auto">
                <div class="eyebrow mb-2">AI 현장 진단</div>
                <h2>공법을 선택하고, 몇 가지만 입력하면 됩니다</h2>
                <p class="muted mt-2">침하복원과 지반보강 중 필요한 공법을 먼저 선택하면 이후 입력 항목이 자동으로 맞춰집니다. 파도바 대학교·델프트 공과대학교 데이터를 기반으로 예상 물량과 국내 유사 시공 실적을 즉시 확인하세요.</p>
            </div>

            <div class="diag-wrap">
                <div class="row g-0">
                    <div class="col-lg-5">
                        <div class="diag-side h-100">
                            <h5 class="fw-bold mb-3"><i class="bi bi-clipboard2-data-fill" style="color:var(--orange);"></i>&nbsp; 현장 조건 입력</h5>
                            <p style="color:rgba(255,255,255,.75); font-size:.9rem;">아래 단계를 따라 입력하면 우측(모바일에서는 하단)에 기술 진단 리포트가 자동으로 생성됩니다.</p>
                            <hr style="border-color:rgba(255,255,255,.15);">
                            <div class="d-flex align-items-start gap-2 mb-3">
                                <i class="bi bi-signpost-split-fill mt-1" style="color:var(--orange);"></i>
                                <div><div class="fw-semibold" style="font-size:.9rem;">공법 선택</div><div style="font-size:.8rem; color:rgba(255,255,255,.6);">침하복원 · 지반보강에 따라 이후 입력 항목이 달라집니다</div></div>
                            </div>
                            <div class="d-flex align-items-start gap-2 mb-3">
                                <i class="bi bi-1-circle-fill mt-1" style="color:var(--orange);"></i>
                                <div><div class="fw-semibold" style="font-size:.9rem;">현장 분류</div><div style="font-size:.8rem; color:rgba(255,255,255,.6);">시설 유형에 따라 하중 조건이 달라집니다</div></div>
                            </div>
                            <div class="d-flex align-items-start gap-2 mb-3">
                                <i class="bi bi-2-circle-fill mt-1" style="color:var(--orange);"></i>
                                <div><div class="fw-semibold" style="font-size:.9rem;">대상 지반</div><div style="font-size:.8rem; color:rgba(255,255,255,.6);">수지의 확산 방식(간극형/뿌리형)이 결정됩니다</div></div>
                            </div>
                            <div class="d-flex align-items-start gap-2 mb-3">
                                <i class="bi bi-3-circle-fill mt-1" style="color:var(--orange);"></i>
                                <div><div class="fw-semibold" style="font-size:.9rem;">상세 조건</div><div style="font-size:.8rem; color:rgba(255,255,255,.6);">슬래브 두께(침하복원) 또는 기초 구분(지반보강)</div></div>
                            </div>
                            <div class="d-flex align-items-start gap-2 mb-3">
                                <i class="bi bi-4-circle-fill mt-1" style="color:var(--orange);"></i>
                                <div><div class="fw-semibold" style="font-size:.9rem;">대상 면적</div><div style="font-size:.8rem; color:rgba(255,255,255,.6);">침하부위 또는 보강대상 총 넓이를 입력합니다</div></div>
                            </div>
                            <div class="d-flex align-items-start gap-2 mb-4">
                                <i class="bi bi-5-circle-fill mt-1" style="color:var(--orange);"></i>
                                <div><div class="fw-semibold" style="font-size:.9rem;">리프팅 목표 (침하복원)</div><div style="font-size:.8rem; color:rgba(255,255,255,.6);">평균·최대 리프팅 높이로 주입 물량을 산정합니다</div></div>
                            </div>
                            <div class="mt-auto pt-3" style="border-top:1px solid rgba(255,255,255,.15);">
                                <div style="font-size:.78rem; color:rgba(255,255,255,.55);">본 진단은 공개된 실내·실증 연구 데이터를 기반으로 한 개략 검토이며, 실제 시공 전 정밀 지반조사가 병행됩니다.</div>
                            </div>
                        </div>
                    </div>
                    <div class="col-lg-7">
                        <div class="diag-form">
                            <form id="proposalForm">
                                <div class="step-label">공법 선택</div>
                                <div class="row g-2 mb-4" id="serviceGroup">
                                    <div class="col-6">
                                        <div class="choice-card active" data-group="service_type" data-value="restoration">
                                            <i class="bi bi-arrow-up-circle"></i>
                                            <div class="ct">침하 복원</div>
                                            <div class="cd">침하된 구조물을 리프팅</div>
                                        </div>
                                    </div>
                                    <div class="col-6">
                                        <div class="choice-card" data-group="service_type" data-value="reinforcement">
                                            <i class="bi bi-shield-check"></i>
                                            <div class="ct">지반 보강</div>
                                            <div class="cd">침하 전 사전 보강</div>
                                        </div>
                                    </div>
                                </div>

                                <div class="step-label">STEP 1 — 현장 분류</div>
                                <div class="row g-2 mb-4" id="sectorGroup">
                                    <div class="col-6 col-md-3">
                                        <div class="choice-card active" data-group="sector" data-value="FACTORY">
                                            <i class="bi bi-building-gear"></i>
                                            <div class="ct">공장·물류창고</div>
                                            <div class="cd">고하중 / 단차</div>
                                        </div>
                                    </div>
                                    <div class="col-6 col-md-3">
                                        <div class="choice-card" data-group="sector" data-value="BUILDING">
                                            <i class="bi bi-building"></i>
                                            <div class="ct">건물 기초</div>
                                            <div class="cd">증축 · 언더피닝</div>
                                        </div>
                                    </div>
                                    <div class="col-6 col-md-3">
                                        <div class="choice-card" data-group="sector" data-value="HIGHWAY">
                                            <i class="bi bi-signpost-split"></i>
                                            <div class="ct">도로·교량</div>
                                            <div class="cd">접속부 침하</div>
                                        </div>
                                    </div>
                                    <div class="col-6 col-md-3">
                                        <div class="choice-card" data-group="sector" data-value="AIRPORT">
                                            <i class="bi bi-airplane"></i>
                                            <div class="ct">공항 활주로</div>
                                            <div class="cd">계류장 슬래브</div>
                                        </div>
                                    </div>
                                </div>

                                <div class="step-label">STEP 2 — 대상 지반 (토질 유형)</div>
                                <div class="row g-2 mb-4" id="soilGroup">
                                    <div class="col-6">
                                        <div class="choice-card active" data-group="soil_type" data-value="granular">
                                            <i class="bi bi-bricks"></i>
                                            <div class="ct">사질토 / 자갈층</div>
                                            <div class="cd">간극 결합체 형성</div>
                                        </div>
                                    </div>
                                    <div class="col-6">
                                        <div class="choice-card" data-group="soil_type" data-value="cohesive">
                                            <i class="bi bi-water"></i>
                                            <div class="ct">점성토 / 실트층</div>
                                            <div class="cd">뿌리형 격자 보강</div>
                                        </div>
                                    </div>
                                </div>

                                <div id="step3Restoration">
                                    <div class="step-label">STEP 3 — 슬래브 두께</div>
                                    <div class="mb-4">
                                        <div class="input-group">
                                            <input type="number" class="form-control" id="slabThickness" value="150" min="50" max="1000" step="10">
                                            <span class="input-group-text">mm</span>
                                        </div>
                                        <div class="form-text">천공 깊이 산정에 사용됩니다 (관 삽입 없이 슬래브를 관통해 즉시 주입)</div>
                                    </div>
                                </div>
                                <div id="step3Reinforcement" class="d-none">
                                    <div class="step-label">STEP 3 — 기초 구분</div>
                                    <div class="row g-2 mb-4">
                                        <div class="col-4">
                                            <div class="choice-card active" data-group="foundation_type" data-value="isolated">
                                                <i class="bi bi-columns-gap"></i>
                                                <div class="ct">단독기초</div>
                                            </div>
                                        </div>
                                        <div class="col-4">
                                            <div class="choice-card" data-group="foundation_type" data-value="strip">
                                                <i class="bi bi-distribute-vertical"></i>
                                                <div class="ct">줄기초</div>
                                            </div>
                                        </div>
                                        <div class="col-4">
                                            <div class="choice-card" data-group="foundation_type" data-value="mat">
                                                <i class="bi bi-grid-3x3-gap"></i>
                                                <div class="ct">바닥기초</div>
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                <div id="step4Restoration">
                                    <div class="step-label">STEP 4 — 침하부위 총 넓이</div>
                                    <div class="mb-4">
                                        <div class="input-group">
                                            <input type="number" class="form-control" id="settlementArea" value="20" min="1" max="5000" step="1">
                                            <span class="input-group-text">㎡</span>
                                        </div>
                                    </div>
                                </div>
                                <div id="step4Reinforcement" class="d-none">
                                    <div class="step-label">STEP 4 — 지반보강 필요 총 넓이</div>
                                    <div class="mb-4">
                                        <div class="input-group">
                                            <input type="number" class="form-control" id="reinforceArea" value="30" min="1" max="5000" step="1">
                                            <span class="input-group-text">㎡</span>
                                        </div>
                                    </div>
                                </div>

                                <div id="step5Restoration">
                                    <div class="step-label">STEP 5 — 평균 및 최대 리프팅 높이</div>
                                    <div class="row g-2 mb-4">
                                        <div class="col-6">
                                            <div class="form-text mb-1">평균 리프팅</div>
                                            <div class="input-group">
                                                <input type="number" class="form-control" id="avgLift" value="15" min="1" max="150" step="1">
                                                <span class="input-group-text">mm</span>
                                            </div>
                                        </div>
                                        <div class="col-6">
                                            <div class="form-text mb-1">최대 리프팅</div>
                                            <div class="input-group">
                                                <input type="number" class="form-control" id="maxLift" value="25" min="1" max="200" step="1">
                                                <span class="input-group-text">mm</span>
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                <button type="button" class="btn btn-cta w-100 py-3" onclick="runDiagnostic()">
                                    <i class="bi bi-stars"></i>&nbsp; 기술 진단 리포트 생성
                                </button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>

            <!-- RESULTS -->
            <div id="resultContainer" class="mt-4" style="display:none;">
                <div class="diag-wrap p-4 p-lg-5">
                    <div class="d-flex align-items-center gap-2 mb-4 flex-wrap">
                        <i class="bi bi-clipboard2-check-fill" style="color:var(--orange); font-size:1.4rem;"></i>
                        <h4 class="fw-bold mb-0">기술 진단 리포트</h4>
                        <span class="badge-sector ms-auto" id="echoService"></span>
                        <span class="badge-sector" id="echoSector"></span>
                    </div>

                    <h6 class="fw-bold mb-3">① 역학 성능 진단 <span class="text-muted fw-normal" style="font-size:.75rem;">(Padua University 실내시험 기반)</span></h6>
                    <div class="row g-3 mb-4" id="engGrid"></div>

                    <h6 class="fw-bold mb-3">② 지반 거동 및 시공 메커니즘</h6>
                    <div id="mechanism_notes" class="mb-4"></div>

                    <h6 class="fw-bold mb-3">③ 실증 데이터 기반 장기 안정성 <span class="text-muted fw-normal" style="font-size:.75rem;">(TU Delft, 2006)</span></h6>
                    <div class="row g-3 mb-4" id="fieldGrid"></div>

                    <h6 class="fw-bold mb-3">④ 예상 물량 산정</h6>
                    <div class="row g-3 mb-2" id="qtyGrid"></div>
                    <div class="mb-4" style="font-size:.8rem; color:var(--muted);"><i class="bi bi-info-circle-fill" style="color:var(--orange);"></i>&nbsp; 위 수치는 입력값 기준 개략 추정치이며, 정확한 물량은 항상 사전 지내력조사(DPT) 후 정확한 물질 소모량이 산출됩니다.</div>

                    <h6 class="fw-bold mb-3">⑤ 표준 시공 정보</h6>
                    <div class="row g-3 mb-4" id="constructionGrid"></div>

                    <h6 class="fw-bold mb-3">⑥ 입증된 국내 유사 시공 실적</h6>
                    <div id="cases_list"></div>
                </div>
            </div>

            <div class="diag-wrap p-5 text-center mt-4" id="emptyNotice">
                <i class="bi bi-arrow-up-circle" style="font-size:2rem; color:var(--muted);"></i>
                <h5 class="text-muted fw-bold mt-2">현장 조건을 선택한 후</h5>
                <p class="text-muted mb-0">[기술 진단 리포트 생성] 버튼을 누르시면 성능 예측 및 실적 매칭 리포트가 출력됩니다.</p>
            </div>
        </div>
    </section>

    <footer class="site-footer">
        <div class="container">
            <div class="row g-4">
                <div class="col-lg-4">
                    <div class="brand-mark mb-2">우레텍 공법</div>
                    <p style="font-size:.85rem;">굴착 없이 침하된 지반과 기초를 복원하고, 연약지반을 사전에 보강하는 팽창성 폴리머 심층주입공법입니다.</p>
                </div>
                <div class="col-lg-4">
                    <h6>참고 문헌</h6>
                    <div class="footer-src-list">
                        · "URETEK공법 시방서", URETEK KOREA Co., Ltd., 2024.<br>
                        · "Uretek Geoplus – Technical notes and laboratory test results", Uretek Technical Staff & University of Padua IMAGE Dept.<br>
                        · R. van Reenen, "Uretek Deep Injection Method – Lifting of settled foundations: Analysis of full scale test results", M.Sc. Thesis, TU Delft, 2006.
                    </div>
                </div>
                <div class="col-lg-4">
                    <h6>바로가기</h6>
                    <div class="d-flex flex-column gap-1" style="font-size:.85rem;">
                        <a href="#why">왜 우레텍인가</a>
                        <a href="#how">공법 원리</a>
                        <a href="#proof">검증 데이터</a>
                        <a href="#diagnosis">현장 진단</a>
                    </div>
                </div>
            </div>
            <hr style="border-color:rgba(255,255,255,.1); margin:32px 0 20px;">
            <div style="font-size:.78rem; color:rgba(255,255,255,.45);">본 페이지의 수치는 공개된 실내·실증 연구 자료를 근거로 한 참고용 데이터이며, 실제 시공 성능은 현장 정밀조사 결과에 따라 달라질 수 있습니다.</div>
        </div>
    </footer>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        let selectedSector = 'FACTORY';
        let selectedSoil = 'granular';
        let selectedService = 'restoration';
        let selectedFoundation = 'isolated';

        function toggleServiceSteps() {
            const isRestoration = selectedService === 'restoration';
            document.getElementById('step3Restoration').classList.toggle('d-none', !isRestoration);
            document.getElementById('step3Reinforcement').classList.toggle('d-none', isRestoration);
            document.getElementById('step4Restoration').classList.toggle('d-none', !isRestoration);
            document.getElementById('step4Reinforcement').classList.toggle('d-none', isRestoration);
            document.getElementById('step5Restoration').classList.toggle('d-none', !isRestoration);
        }

        document.querySelectorAll('.choice-card').forEach(card => {
            card.addEventListener('click', () => {
                const group = card.dataset.group;
                document.querySelectorAll('.choice-card[data-group="' + group + '"]').forEach(c => c.classList.remove('active'));
                card.classList.add('active');
                if (group === 'sector') selectedSector = card.dataset.value;
                if (group === 'soil_type') selectedSoil = card.dataset.value;
                if (group === 'foundation_type') selectedFoundation = card.dataset.value;
                if (group === 'service_type') {
                    selectedService = card.dataset.value;
                    toggleServiceSteps();
                }
            });
        });

        const sectorLabels = {FACTORY: '공장·물류창고', BUILDING: '건물 기초', HIGHWAY: '도로·교량', AIRPORT: '공항 활주로'};
        const serviceLabels = {restoration: '침하 복원', reinforcement: '지반 보강'};

        function runDiagnostic() {
            const payload = { service_type: selectedService, sector: selectedSector, soil_type: selectedSoil };
            if (selectedService === 'restoration') {
                payload.slab_thickness = document.getElementById('slabThickness').value;
                payload.settlement_area = document.getElementById('settlementArea').value;
                payload.avg_lift = document.getElementById('avgLift').value;
                payload.max_lift = document.getElementById('maxLift').value;
            } else {
                payload.foundation_type = selectedFoundation;
                payload.reinforce_area = document.getElementById('reinforceArea').value;
            }

            fetch('/api/diagnostic', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('emptyNotice').style.display = 'none';
                document.getElementById('resultContainer').style.display = 'block';
                document.getElementById('echoSector').innerText = sectorLabels[selectedSector];
                document.getElementById('echoService').innerText = serviceLabels[selectedService];

                // Engineering data grid
                let engHtml = '';
                data.engineering_data.forEach(m => {
                    engHtml += `
                        <div class="col-md-4 col-6">
                            <div class="result-metric">
                                <div class="lbl">${m.label}</div>
                                <div class="val">${m.value}</div>
                                <div class="bar-track"><div class="bar-fill" style="width:${m.bar}%;"></div></div>
                            </div>
                        </div>`;
                });
                document.getElementById('engGrid').innerHTML = engHtml;

                // Mechanism notes
                let mechHtml = '';
                data.mechanism_report.forEach(note => {
                    mechHtml += `<div class="note-card">${note.text}<span class="src">${note.src}</span></div>`;
                });
                document.getElementById('mechanism_notes').innerHTML = mechHtml;

                // Field validation grid
                let fieldHtml = '';
                data.field_validation.forEach(f => {
                    fieldHtml += `
                        <div class="col-md-4 col-6">
                            <div class="result-metric">
                                <div class="lbl">${f.label}</div>
                                <div class="val">${f.value}</div>
                            </div>
                        </div>`;
                });
                document.getElementById('fieldGrid').innerHTML = fieldHtml;

                // Quantity estimate
                let qtyHtml = '';
                data.quantity_estimate.forEach(q => {
                    qtyHtml += `
                        <div class="col-md-3 col-6">
                            <div class="result-metric text-center">
                                <div class="val" style="font-size:1rem;">${q.value}</div>
                                <div class="lbl mt-1">${q.label}</div>
                            </div>
                        </div>`;
                });
                document.getElementById('qtyGrid').innerHTML = qtyHtml;

                // Construction info
                let ciHtml = '';
                data.construction_info.forEach(c => {
                    ciHtml += `
                        <div class="col-md-3 col-6">
                            <div class="result-metric text-center">
                                <div class="val" style="font-size:1rem;">${c.value}</div>
                                <div class="lbl mt-1">${c.label}</div>
                            </div>
                        </div>`;
                });
                document.getElementById('constructionGrid').innerHTML = ciHtml;

                // Case list
                let caseHtml = '';
                if (data.proven_track_records.length === 0) {
                    caseHtml = '<div class="text-muted" style="font-size:.9rem;">해당 분류의 세부 실적 데이터가 준비 중입니다. 담당 엔지니어에게 문의해 주세요.</div>';
                }
                data.proven_track_records.forEach(c => {
                    caseHtml += `
                        <div class="case-item">
                            <div class="d-flex w-100 justify-content-between align-items-start">
                                <h6 class="mb-1 fw-bold">${c.name}</h6>
                                <span class="badge-sector">${c.client}</span>
                            </div>
                            <small class="text-muted d-block mt-1">※ 공사 내용: ${c.desc}</small>
                        </div>
                    `;
                });
                document.getElementById('cases_list').innerHTML = caseHtml;

                document.getElementById('resultContainer').scrollIntoView({behavior:'smooth', block:'start'});
            });
        }
    </script>
</body>
</html>
"""

# [AI 자가 진단 및 데이터 연산 API 라우터]
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/diagnostic', methods=['POST'])
def diagnostic():
    data = request.json
    service_type = data.get('service_type', 'restoration')  # restoration(침하복원) | reinforcement(지반보강)
    sector = data.get('sector')
    soil_type = data.get('soil_type')

    # 1. 파도바 대학교(University of Padua, IMAGE Dept.) 실험식 기반 물리계수 계산
    #    출처: Uretek Geoplus Technical Notes, Part 2 (55개 샘플 압축시험, 14개 샘플 인장시험 회귀식)
    gamma = 2.0  # 표준 적용 밀도(현장 평균값), 유효범위 0.5~3.3 kN/m3
    sigma_compress = 0.53 * (gamma ** 2) + 0.05 * gamma + 0.10       # 압축강도 회귀식
    elastic_modulus = 25.90 * gamma + 1.97                            # 탄성계수 E(1%) 회귀식
    tensile_strength = 0.21 * (gamma ** 2) + 0.55 * gamma - 0.01       # 인장강도 회귀식

    engineering_data = [
        {"label": "최대 팽창 압력", "value": "10,000 kPa (≈1,000 ton/㎡)", "bar": 100},
        {"label": "압축강도 (σ, 밀도 2.0 기준)", "value": f"{sigma_compress:.2f} MPa", "bar": min(100, sigma_compress / 6 * 100)},
        {"label": "탄성계수 E(1%)", "value": f"{elastic_modulus:.1f} MPa (느슨한 모래 수준)", "bar": min(100, elastic_modulus / 85 * 100)},
        {"label": "인장강도", "value": f"{tensile_strength:.2f} MPa", "bar": min(100, tensile_strength / 8 * 100)},
        {"label": "투수계수", "value": "10⁻⁸ m/s (점토 수준 차수)", "bar": 92},
        {"label": "경화 후 비중", "value": "150~300 kg/㎥ (평균 200 kg/㎥)", "bar": 35},
    ]

    # 2. 델프트 공과대학교(TU Delft) 실증실험 기반 지반 거동 메커니즘 분기
    #    출처: van Reenen, "Uretek Deep Injection Method", M.Sc. Thesis, TU Delft, 2006
    mechanism_report = []
    if soil_type == "granular":
        mechanism_report.append({
            "text": "사질토·자갈층: 수지가 입자 간극을 완전히 침투해 수리학적 결합재로 작용하며, 즉시 고강도의 단일 고형체(Monolithic Conglomerate)를 형성합니다.",
            "src": "출처: Uretek Geoplus 기술문서 Part 1-a"
        })
    else:
        mechanism_report.append({
            "text": "점성토·실트층: 간극 침투 대신 식물 뿌리와 유사한 조밀한 격자 구조(Lattice Strands)를 형성하여 주변 지반을 압축·보강하고 유효응력을 증가시킵니다.",
            "src": "출처: Uretek Geoplus 기술문서 Part 1-a"
        })

    mechanism_report.append({
        "text": "수지는 항상 최소 저항 경로를 따라 확산되며, 서로 다른 토층의 경계면을 우선적으로 파고들어 두께 약 1cm의 원반형(disc) 균열을 형성합니다. 수평응력이 커지다 수직응력과 같아지는 순간 수평 균열이 발생하며, 이 힘이 곧 리프팅력으로 전환됩니다.",
        "src": "출처: TU Delft, van Reenen(2006) 7.1~7.2장 (굴착 단면 실측 검증)"
    })

    if service_type == 'restoration':
        mechanism_report.append({
            "text": "주입된 2액형 원료는 지중에서 반응하며 평균 약 5배 팽창합니다(원료 비중 약 1,000kg/㎥ → 경화 후 평균 비중 200kg/㎥). 실물 규모 실증실험에서 팽창된 수지 부피 대비 기초 자체 리프팅 부피의 비율은 약 5%로 측정되었으며, 아래 예상 원료량은 이 팽창율과 리프팅 비율을 함께 반영해 산정한 중량(kg) 기준입니다.",
            "src": "출처: TU Delft, van Reenen(2006) 8.2절(팽창율), 9장 표 9.1(리프팅 비율)"
        })
    else:
        mechanism_report.append({
            "text": "지반보강은 침하가 발생하기 전 연약지반의 지지력과 전단강도를 사전에 강화하여, 향후 침하 발생과 복원 공사 비용을 예방하는 효과가 있습니다. 대상 면적 전반에 격자형으로 주입해 지내력을 균등하게 향상시킵니다.",
            "src": "출처: URETEK KOREA 공법 시방서(2024) 1-1항"
        })

    mechanism_report.append({
        "text": "물질 주입 전·후 Dynamic Penetrometer Test(DPT, 동적관입시험)로 원지반의 강성·강도 변화를 비교 검증합니다. 실증실험에서는 유의미한 변화가 나타나지 않았는데, 이는 수지의 에너지가 지반을 다지는 데 쓰이기보다 구조물을 들어올리거나 지지력을 보강하는 데 집중된다는 것을 의미하며, 기존 구조물의 하중 분포를 교란하지 않고 안전하게 시공할 수 있음을 뒷받침합니다.",
        "src": "출처: URETEK KOREA 공법 시방서(2024) 2-7항, TU Delft van Reenen(2006) 6장"
    })

    # 3. 실증 데이터 기반 장기 안정성 지표 (부하 조건에 따라 분기)
    high_load_sectors = {"FACTORY", "AIRPORT", "HIGHWAY"}
    if sector in high_load_sectors:
        field_validation = [
            {"label": "적용 하중 구간", "value": "약 500 kPa (고하중 시설 기준)"},
            {"label": "50년 후 예상 크리프 변형률", "value": "4% 미만"},
            {"label": "수지층 5cm 기준 장기 침하 환산", "value": "약 2mm 이내"},
        ]
    else:
        field_validation = [
            {"label": "적용 하중 구간", "value": "약 100 kPa (일반 건물 하중 기준)"},
            {"label": "50년 후 예상 크리프 변형률", "value": "1% 미만"},
            {"label": "수지층 5cm 기준 장기 침하 환산", "value": "0.5~2mm"},
        ]

    # 4. 서비스 유형별 예상 물량 산정
    #    격자 간격은 URETEK KOREA 공법 시방서(2024) 2-2⑥ 1.2~2.0m 범위의 중간값을 표준 가정으로 사용
    GRID_SPACING = 1.6
    AVG_EXPANSION_RATIO = 5    # 평균 팽창율: 원료 비중(약 1,000kg/㎥) ÷ 경화 후 평균 비중(200kg/㎥), TU Delft van Reenen(2006) 8.2절
    LIFT_TO_EXPANDED_RATIO = 0.05  # 기초 리프팅 부피 : 팽창 후 수지 부피, TU Delft van Reenen(2006) 9장 표 9.1
    RAW_DENSITY_KG_PER_L = 1.0     # 미반응 원료(2액형) 비중, 물과 유사 — Uretek Geoplus 기술문서/시방서 1-1항
    # 원료 필요량(kg) = 목표 리프팅 부피(L) ÷ (팽창 전 리프팅 비율 × 평균 팽창율) × 원료 비중
    LIFT_TO_RAW_RATIO = LIFT_TO_EXPANDED_RATIO * AVG_EXPANSION_RATIO  # ≈ 0.25
    FOUNDATION_LABELS = {"isolated": "단독기초", "strip": "줄기초", "mat": "바닥기초"}
    PATTERN_NOTES = {
        "isolated": "기둥·독립기초 하부에 점형 집중 배치",
        "strip": "줄기초 선형을 따라 1.2~2.0m 간격 열(列)형 배치",
        "mat": "바닥·매트기초 전면에 균등 격자형 배치",
    }

    if service_type == 'restoration':
        slab_thickness = float(data.get('slab_thickness', 150) or 150)
        settlement_area = float(data.get('settlement_area', 20) or 20)
        avg_lift = float(data.get('avg_lift', 15) or 15)
        max_lift = max(float(data.get('max_lift', 25) or 25), avg_lift)

        # 리프팅 목표 부피(L) = 면적(㎡) × 높이(mm) — 1㎡×1mm = 1L
        avg_lift_volume_l = settlement_area * avg_lift
        max_lift_volume_l = settlement_area * max_lift
        avg_weight_kg = avg_lift_volume_l / LIFT_TO_RAW_RATIO * RAW_DENSITY_KG_PER_L
        max_weight_kg = max_lift_volume_l / LIFT_TO_RAW_RATIO * RAW_DENSITY_KG_PER_L
        injection_points = max(1, math.ceil(settlement_area / (GRID_SPACING ** 2)))
        # 침하복원은 대부분 관 삽입 없이 슬래브를 관통 천공한 그 구멍에 건 인젝터(Gun Injector)로 즉시 주입한다.
        drill_depth = slab_thickness

        quantity_estimate = [
            {"label": "예상 필요 원료량 (평균 리프팅 기준, 팽창 반영)", "value": f"약 {avg_weight_kg:,.0f} kg"},
            {"label": "설계 여유 원료량 (최대 리프팅 기준, 팽창 반영)", "value": f"약 {max_weight_kg:,.0f} kg"},
            {"label": "예상 주입공 수 (격자 1.6m 기준)", "value": f"약 {injection_points}개소"},
            {"label": "예상 천공 깊이", "value": f"{drill_depth:,.0f} mm (슬래브 관통, 관 삽입 없이 건 인젝터로 즉시 주입)"},
        ]
        field_validation.append({"label": "침하부위 총 넓이", "value": f"{settlement_area:,.0f} ㎡"})
        field_validation.append({"label": "목표 리프팅 높이 (평균/최대)", "value": f"{avg_lift:.0f} / {max_lift:.0f} mm"})
    else:
        foundation_type = data.get('foundation_type', 'isolated')
        reinforce_area = float(data.get('reinforce_area', 30) or 30)
        injection_points = max(1, math.ceil(reinforce_area / (GRID_SPACING ** 2)))

        quantity_estimate = [
            {"label": "적용 기초 유형", "value": FOUNDATION_LABELS.get(foundation_type, foundation_type)},
            {"label": "배치 패턴", "value": PATTERN_NOTES.get(foundation_type, "")},
            {"label": "예상 주입공 수 (격자 1.6m 기준)", "value": f"약 {injection_points}개소"},
            {"label": "예상 천공 깊이", "value": "기초 저면까지 + 관입 1,000mm (표준)"},
        ]
        field_validation.append({"label": "지반보강 필요 총 넓이", "value": f"{reinforce_area:,.0f} ㎡"})

    # 5. 표준 시공 정보 (URETEK KOREA 공법 시방서 2024, 2-2·2-4·2-5항 기준 고정값)
    #    침하복원은 관 삽입 없이 건 인젝터(Gun Injector)로 즉시 주입, 지반보강은 동파이프 주입관을 삽입해 시공
    if service_type == 'restoration':
        injection_tool_info = {"label": "주입 방식", "value": "건 인젝터(Gun Injector) 직접 주입, 관 삽입 없음"}
    else:
        injection_tool_info = {"label": "주입관 재질", "value": "Φ12.7mm 동파이프"}

    construction_info = [
        {"label": "천공 직경", "value": "16 mm (햄머드릴)"},
        {"label": "격자 간격", "value": "1.2 ~ 2.0 m"},
        injection_tool_info,
        {"label": "반응 개시 / 강도 90% 도달", "value": "수초 이내 / 15분 이내"},
    ]

    # 6. 데이터베이스에서 분류 일치 실적 필터링
    matched_cases = [r for r in URETEK_RECORDS if r["sector"] == sector]

    return jsonify({
        "engineering_data": engineering_data,
        "mechanism_report": mechanism_report,
        "field_validation": field_validation,
        "quantity_estimate": quantity_estimate,
        "construction_info": construction_info,
        "proven_track_records": matched_cases
    })

if __name__ == '__main__':
    # 클라우드 배포용 포트 설정 바인딩
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
