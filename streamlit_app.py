import streamlit as st
import pandas as pd
import numpy as np

# ページ設定
st.set_page_config(
    page_title="新NISA×生命保険：攻めと守りの家計バランスシミュレーター（DINKs版）",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# カスタムCSS
st.markdown("""
<style>
    .main {
        background-color: #fcfcfc;
    }
    h1, h2, h3 {
        color: #2F5496 !important;
        font-family: 'Helvetica Neue', Arial, sans-serif;
    }
    .stButton>button {
        background-color: #2F5496;
        color: white;
        border-radius: 8px;
        width: 100%;
        height: 50px;
        font-size: 18px;
        font-weight: bold;
        border: none;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #1F3864;
        transform: translateY(-2px);
    }
    .card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #2F5496;
        margin-bottom: 20px;
    }
    .card-nisa {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #2E7D32;
        margin-bottom: 20px;
    }
    .card-danger {
        background-color: #fff8f8;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #C62828;
        margin-bottom: 20px;
    }
    .highlight {
        font-size: 24px;
        font-weight: bold;
        color: #2F5496;
    }
    .highlight-nisa {
        font-size: 24px;
        font-weight: bold;
        color: #2E7D32;
    }
    .highlight-danger {
        font-size: 24px;
        font-weight: bold;
        color: #C62828;
    }
</style>
""", unsafe_allow_html=True)

# アプリヘッダー
st.title("🛡️ 攻めと守りの家計シミュレーター（DINKs・夫婦2人世帯版）")
st.markdown("---")
st.write("##### 2026年改正保険業法「ロ方式」対応準拠 ｜ 子なし夫婦・共働き世帯専用モデル")
st.write("子どもがいないご夫婦向けに「教育資金」の代わりに「老後の引退資金準備」を設定。国の遺族年金（厚生年金・若い夫の55歳の壁・妻死亡時の0円リスク）、団信ローン免除（持ち家）、さらに新NISAでのセカンドライフ資金複利増殖効果まで完全に考慮した家計最適化システムです。")

st.markdown("### STEP 1：ご夫婦基本情報の入力")

col1, col2 = st.columns(2)
with col1:
    age_owner = st.number_input("世帯主（本人）の現在の年齢（歳）", min_value=18, max_value=65, value=32, step=1, key="owner_age")
    age_partner = st.number_input("配偶者様の現在の年齢（歳）", min_value=18, max_value=65, value=30, step=1, key="partner_age")
    
    # 世帯主の働き方（直観的な横並びラジオボタン）
    job_type = st.radio("世帯主の働き方", ["会社員・公務員（厚生年金）", "自営業・フリーランス（国民年金のみ）"], index=0, horizontal=True)
    
with col2:
    annual_income = st.slider("現在の世帯主の年収（万円）", min_value=200, max_value=1500, value=500, step=50)
    
    # 配偶者様の働き方
    partner_job = st.radio("配偶者様の働き方", ["専業主婦・主夫", "パート・アルバイト", "会社員フルタイム", "自営業"], index=2, horizontal=True)
    if partner_job == "専業主婦・主夫":
        partner_income = 0
    elif partner_job == "パート・アルバイト":
        partner_income = st.slider("配偶者様の年収（万円）", min_value=50, max_value=150, value=100, step=10, key="partner_income_p")
    else:
        partner_income = st.slider("配偶者様の年収（万円）", min_value=150, max_value=1000, value=300, step=50, key="partner_income_f")

# 配偶者の手取り月収
partner_takehome_monthly = round((partner_income * 10000 * 0.8) / 12)

st.write("---")
st.write("### STEP 2：【老後・セカンドライフ】将来の資産形成の目標設定")
st.write("子どもがいないご夫婦にとって、最大の「攻め（増やす）」の目的は豊かなセカンドライフ（老後資金）の準備です。新NISAの目標を設定します。")

col_ret1, col_ret2 = st.columns(2)
with col_ret1:
    target_retire_age = st.slider("目標とする引退・リタイア年齢（歳）", min_value=50, max_value=75, value=65, step=1)
    target_retirement_fund = st.slider("引退までに新NISA等で準備したい目標老後資金（万円）", min_value=500, max_value=5000, value=2000, step=100)
with col_ret2:
    current_savings_for_retirement = st.slider("現在すでに貯まっている老後用の資産・預貯金（万円）", min_value=0, max_value=3000, value=300, step=50)
    
# 準備期間の算出
years_to_retire = max(target_retire_age - age_owner, 1)
# 残り必要な目標額（万円）
remaining_target_fund_yen = max((target_retirement_fund - current_savings_for_retirement) * 10000, 0)

st.info(f"💡 引退目標の {target_retire_age} 歳まで、残り準備期間は **{years_to_retire} 年間** です。これから新規に新NISA等で準備すべき残りの目標老後総額は **約 {remaining_target_fund_yen/10000:,.0f} 万円** となります。")

st.write("---")
st.write("### STEP 3：【住まい連動】住居タイプ・収支・保険予算の入力")
st.write("万が一の際に住宅ローンが免除（団信）されるかどうかの住まいタイプと、医療・がん等の絶対に必要なセーフティネット保険料の設定です。")

col_housing1, col_housing2 = st.columns(2)
with col_housing1:
    house_type = st.radio("住まいのタイプ", ["持ち家（一戸建て）", "持ち家（分譲マンション）", "賃貸（アパート・マンション）"], index=1)
    current_housing_cost = st.slider("現在の住居費（月々のローン・家賃：円）", min_value=0, max_value=300000, value=100000, step=5000)
with col_housing2:
    living_cost_ex_housing = st.slider("万が一の際、住居費以外に必要な基本生活費（円）", min_value=50000, max_value=500000, value=180000, step=5000)
    current_premium = st.slider("現在の毎月の【生命・医療・がん等】総保険料（円）", min_value=0, max_value=100000, value=15000, step=1000)

col_savings1, col_savings2 = st.columns(2)
with col_savings1:
    savings_deduction = st.slider("万が一の際、現在の既存貯蓄から補填できる月額（円）", min_value=0, max_value=300000, value=30000, step=5000)
with col_savings2:
    nisa_premium = st.slider("現在の毎月のNISA積立額（円）", min_value=0, max_value=200000, value=30000, step=5000)

col_med1, col_med2 = st.columns(2)
with col_med1:
    needed_medical_premium = st.slider("見直し後に残す、医療・がん・傷害保険等の合計予算（円/月）", min_value=0, max_value=30000, value=4000, step=1000)
with col_med2:
    st.info("💡 高額療養費制度などの『公的医療保険』を前提に引き算し、病気やがんに備えるための『本当に必要な最低限のセーフティネット医療がん保険料』を解約せずに予算としてしっかり残します。")

partner_outsource_cost = 0
if partner_income > 0:
    st.write("##### 👩‍💼 【共働き限定】配偶者様（妻）に万が一があった場合の設定")
    col_part_out1, col_part_out2 = st.columns(2)
    with col_part_out1:
        partner_outsource_cost = st.slider("万が一の際、家事や生活サポート、追加で発生する外注費（円/月）", min_value=0, max_value=150000, value=30000, step=5000, key="partner_outsource")
    with col_part_out2:
        st.info("💡 シッター代、延長保育、家事代行、外食や惣菜の増加など、片親になった際に発生する『新たな家事育児外注費』の目安を設定します。")
    st.write("---")

st.write("##### 📈 新NISAの運用シミュレーション設定")
col_nisa1, col_nisa2 = st.columns(2)
with col_nisa1:
    nisa_rate = st.slider("想定運用利回り（年利・%）", min_value=1.0, max_value=10.0, value=4.0, step=0.5)
with col_nisa2:
    st.info("💡 設定した利回りで、保険料見直しによって浮いたお金を上乗せ積立した場合の複利運用予測を算出します。")

# 継続住居費の判定
if house_type == "持ち家（一戸建て）":
    future_housing_cost = 0
    housing_explanation = "👉 団体信用生命保険（団信）によりローンは全額免除（0円）となります。※固定資産税や修繕維持費は住居費以外の基本生活費に含まれます。"
elif house_type == "持ち家（分譲マンション）":
    future_housing_cost = 30000
    housing_explanation = "👉 団信によりローンは全額免除となりますが、マンション特有の「管理費・修繕積立金・駐車場代」等の維持実費として月々30,000円が継続発生すると仮定します。"
else:
    future_housing_cost = current_housing_cost
    housing_explanation = f"👉 ご遺族のみになっても現在の家賃（月額 {current_housing_cost:,.0f} 円）がそのまま継続発生します。"

# 必要生活費
needed_living_cost = future_housing_cost + living_cost_ex_housing

# 遺族年金（子なし）の自動計算
if "会社員" in job_type:
    # 遺族基礎年金は子どもがいないため0円。遺族厚生年金のみ
    pension_monthly = round((annual_income * 10000 * 0.005481 * 25 * 0.75) / 12)
else:
    # 自営業で子なしの場合、遺族年金（基礎・厚生）は一律「0円」
    pension_monthly = 0

# 万が一の月々の生活不足額
net_shortfall_monthly = needed_living_cost - pension_monthly - partner_takehome_monthly - savings_deduction
if net_shortfall_monthly < 0:
    net_shortfall_monthly = 0

# 究極の必要保障総額
ultimate_needed_coverage = net_shortfall_monthly * 12 * years_to_retire

# 保険見直しシミュレーション
new_premium = 3000 # 子なし死亡保障は非常に安いため3,000円想定
floating_money = current_premium - new_premium - needed_medical_premium
if floating_money < 0:
    floating_money = 0

# 新NISA積立複利計算
total_monthly_nisa = nisa_premium + floating_money

def calc_future_value(monthly, rate, years):
    if rate == 0:
        return monthly * 12 * years
    r_monthly = rate / 12
    n_months = years * 12
    return monthly * ((1 + r_monthly)**n_months - 1) / r_monthly

fv_base_only = calc_future_value(nisa_premium, nisa_rate / 100.0, years_to_retire)
fv_total = calc_future_value(total_monthly_nisa, nisa_rate / 100.0, years_to_retire)
nisa_diff = fv_total - fv_base_only

# 共働き配偶者の手取り収入HTMLパーツ
partner_income_html = ""
if partner_income > 0:
    partner_income_html = f"<p><b>🙋 共働きによる配偶者様の手取り月収：</b><br>およそ <span class='highlight'>月額 {partner_takehome_monthly:,.0f} 円</span> （配偶者年収 {partner_income} 万円）が家計の支えとして継続されます。</p>"
else:
    partner_income_html = "<p>※現在は専業主婦・主夫のため、配偶者様の現在の継続収入はありません。</p>"

st.write("---")
st.write("### STEP 4：診断結果")

# 1. 住居と生活費の引き算（土台）
st.markdown(f"""
<div class="card">
    <h4>① 万が一の際のご遺族の「住居費」と「生活費の土台」</h4>
    <p><b>🏠 お選びいただいた住居タイプ： {house_type}</b><br>
    {housing_explanation}</p>
    <p><b>🏢 国からの遺族年金（子どもがいないご夫婦）：</b><br>
    およそ <span class="highlight">月額 {pension_monthly:,.0f} 円</span> {"（※自営業で子なしのため、国の遺族年金は完全0円となります）" if pension_monthly == 0 else "（※遺族厚生年金のみ。遺族基礎年金は子どもがいないため0円です。配偶者様が死亡時30歳未満なら5年間有期、30歳以上なら一生涯支給）"}</p>
    {partner_income_html}
</div>
""", unsafe_allow_html=True)

# 2. 本当の必要保障額
st.markdown(f"""
<div class="card-danger">
    <h4>② 運命の「引き算」と本当に必要な保障</h4>
    <p>万が一の際のご遺族の生活費（住居費 {future_housing_cost:,.0f} 円 ＋ 基本生活費 {living_cost_ex_housing:,.0f} 円 ＝ 合計 {needed_living_cost:,.0f} 円）から、国の年金（{pension_monthly:,.0f} 円）、配偶者様の手取り収入（{partner_takehome_monthly:,.0f} 円）、現在の貯蓄からの補填（{savings_deduction:,.0f} 円）を引き算すると…<br>
    リタイア目標までの生活費の不足額は、わずか <span class="highlight-danger">月額 {net_shortfall_monthly:,.0f} 円</span> まで小さく抑えられます！</p>
    <p><b>〇〇様が生命保険で本当に遺すべき「究極の必要保障総額」は、 <span class="highlight-danger">{ultimate_needed_coverage:,.0f} 円</span></b> となります！<br>
    <small>※子どもがいないため高額な教育資金の上乗せがなく、必要保障額は驚くほどコンパクトにスリム化されます。</small></p>
</div>
""", unsafe_allow_html=True)

# 3. 保険見直しによるNISA加速効果
st.markdown(f"""
<div class="card-nisa">
    <h4>③ 保険の見直しによる「新NISA（老後資金）」の加速効果</h4>
    <p>本当に必要な死亡保障（割安な収入保障保険：月額約 {new_premium:,.0f} 円想定）にスマートに見直し、さらに<b>病気やがん、ケガに備える『医療セーフティネット予算（月額約 {needed_medical_premium:,.0f} 円）』をしっかりと確保・維持</b>した場合…<br>
    すべて守りを固めたうえで、今より毎月 <span class="highlight-nisa">約 {floating_money:,.0f} 円</span> の安全なお財布のゆとり（投資余力）が生まれます！</p>
    <p>この浮いたお金をすべて「新NISA」に上乗せして、引退する {target_retire_age} 歳（残り {years_to_retire} 年間）まで積立運用（年利{nisa_rate}%想定）した場合：<br>
    上乗せをしない場合と比べて、引退時には <b>投資元本が約 {floating_money * 12 * years_to_retire:,.0f} 円</b> 多く積み上がり、<br>
    将来の老後積立総額（予測）は、なんと <span class="highlight-nisa">約 {nisa_diff:,.0f} 円も多く増える</span> ことになります！</p>
</div>
""", unsafe_allow_html=True)

# 👩‍💼 【共働き必見】配偶者（妻）に万が一があった場合の引き算診断結果（エクスパンダー）
partner_needed_coverage = 0
partner_shortfall_monthly = 0
if partner_income > 0:
    partner_shortfall_monthly = partner_takehome_monthly + partner_outsource_cost
    partner_needed_coverage = partner_shortfall_monthly * 12 * years_to_retire
    
    with st.expander("👩‍💼 【共働き必見】配偶者（妻）に万が一があった場合の『もう一つの引き算』を確認する"):
        st.markdown(f"""
        <div class="card-danger" style="border-left: 5px solid #FF9800 !important;">
            <h4 style="color: #FF9800 !important;">🌸 奥様に万が一の際のご家族の「家計の穴」</h4>
            <p><b>1. 失われる奥様の手取り月収：</b><br>
            およそ <span class="highlight" style="color: #FF9800;">月額 {partner_takehome_monthly:,.0f} 円</span> が一瞬で消失します。</p>
            <p><b>2. 新たに発生する家事サポート外注費：</b><br>
            民間家事代行や外食の増加などとして、およそ <span class="highlight" style="color: #FF9800;">月額 {partner_outsource_cost:,.0f} 円</span> の追加出費が必要になります。</p>
            <p><b>3. 国からの遺族年金（公的保障の厳しい男女格差）：</b><br>
            若いご主人様（55歳未満）への遺族年金は、国の厳しい法律により<b>一律『0円（受給不可：55歳の壁）』</b>となります。</p>
        </div>
        
        <div class="card-danger" style="border-left: 5px solid #E65100 !important;">
            <h4 style="color: #E65100 !important;">⚖️ 引き算した結果、本当に必要な「奥様側の保障額」</h4>
            <p>失われる奥様の収入（{partner_takehome_monthly:,.0f} 円） ＋ 追加外注費（{partner_outsource_cost:,.0f} 円）から、国の遺族年金（0円）を引き算すると…<br>
            奥様死亡時の本当の生活費不足額は、<b>月額 {partner_shortfall_monthly:,.0f} 円</b> がそのままの重みで旦那様に襲いかかります。</p>
            <p>引退までの期間（{years_to_retire}年間）を考慮した、<br>
            <b>奥様（配偶者）が生命保険で本当に遺すべき「究極の必要保障総額」は、 <span class="highlight-danger">{partner_needed_coverage:,.0f} 円</span></b> となります！</p>
            <p><b>💡 プロからの夫婦W（ダブル）保障のすすめ：</b><br>
            奥様のこの不足額は、高い死亡保険に入る必要は全くありません。<br>
            <b>月々わずか 1,500円程度</b> の奥様用「収入保障保険」を1本旦那様（3,000円）にプラスするだけで、<b>夫婦2人合計：月額約4,500円</b>という、家計を一切圧迫しない最強のW保障が完成します！</p>
        </div>
        """, unsafe_allow_html=True)

# 可視化グラフ
st.write(f"##### 📊 {target_retire_age}歳（リタイア時）の新NISA資産予測（年利{nisa_rate}%想定）")
chart_data = pd.DataFrame(
    [fv_base_only, fv_total],
    index=["現在の積立のみ（追加なし）", "保険を見直して積立を上乗せした場合"],
    columns=["積立資産予測（円）"]
)
st.bar_chart(chart_data)

st.write("---")
st.write("### STEP 5：公式ホームページ相談・予約")

# 診断結果をコピーして公式HPお問合せにペーストするスマートな導線
result_text = f"""【攻めと守りの家計バランス診断結果（夫婦2人世帯・DINKs専用モデル）】
■世帯主様のご年齢：{age_owner}歳（{job_type}）
■配偶者様のご年齢：{age_partner}歳（{partner_job} / 年収：{partner_income}万円）
■目標リタイア年齢：{target_retire_age}歳（積立期間：{years_to_retire}年）
■目標老後資金：{target_retirement_fund}万円
■住まい：{house_type}（現在住居費：{current_housing_cost:,.0f}円 ➡ 万が一の継続住居費：{future_housing_cost:,.0f}円）
■国の遺族年金：月額 約{pension_monthly:,.0f}円
■配偶者様手取り収入：月額 約{partner_takehome_monthly:,.0f}円
■世帯主（夫）側の本当の生活不足額：月額 約{net_shortfall_monthly:,.0f}円
■世帯主（夫）側の本当の必要保障総額：約{ultimate_needed_coverage:,.0f}円
■維持する医療・がん保険等予算：月額 約{needed_medical_premium:,.0f}円
■保険見直しで生まれる投資余力：月額 約{floating_money:,.0f}円
■新NISA想定利回り：年利 {nisa_rate}%
■リタイア時点のNISA上乗せ効果：約{nisa_diff:,.0f}円
{f'■【奥様万が一】追加外注費：月額 {partner_outsource_cost:,.0f}円' if partner_income > 0 else ''}
{f'■【奥様万が一】国の遺族年金：月額 0円（若い夫は厚生年金55歳の壁により受給不可）' if partner_income > 0 else ''}
{f'■【奥様万が一】奥様側の本当の必要保障総額：約{partner_needed_coverage:,.0f}円' if partner_income > 0 else ''}

この結果をもとに、具体的な家計改善プラン（SOMPOひまわり生命の一社専属プラン等）の相談を希望します。"""

dynamic_key = f"textarea_dinks_{age_owner}_{age_partner}_{job_type}_{annual_income}_{partner_job}_{partner_income}_{house_type}_{current_housing_cost}_{living_cost_ex_housing}_{needed_living_cost}_{current_premium}_{nisa_premium}_{nisa_rate}_{partner_outsource_cost}_{needed_medical_premium}_{target_retire_age}_{target_retirement_fund}_{current_savings_for_retirement}"
st.text_area("📋 お問合せフォーム送信用 診断結果テキスト（コピーして お問合せフォームに貼り付けてください）", value=result_text, height=220, key=dynamic_key)

st.markdown("""
<div style="background-color: #E8F5E9; padding: 15px; border-radius: 8px; border: 1px solid #C8E6C9; text-align: center; margin-bottom: 20px;">
    <p style="color: #2E7D32; font-weight: bold; margin-bottom: 5px;">🏢 公式ホームページで予約相談</p>
    <p style="font-size: 14px; color: #333; margin-bottom: 10px;">上記の診断結果をコピーして、以下のボタンから当店公式ホームページ お問合せフォームに送っていただくと、３0分のオンライン・対面無料相談（ライフプラン個別診断）の予約枠を優先確保いたします！</p>
</div>
""", unsafe_allow_html=True)

st.link_button("🏢 当店の公式ホームページお問合せに結果を送って相談する", "https://seisompo-agent.com/contact-us/", key="link_button_dinks")
