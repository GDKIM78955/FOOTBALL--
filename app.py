# =========================================================
# === [PART 1] 임포트 & 카페 다크 카드 / 이미지 복사 엔진 ===
# =========================================================
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import re
import time
import json
from database import (
    load_sheet_data,
    get_gspread_client,
    load_drive_logo_map,
    get_logo_base64_src
)
from infographics import (
    generate_naver_injury_infographic,
    render_clipboard_component,
    combine_naver_infographics
)


def get_role_badge_html_dark(role):
    role_str = str(role).strip() if role else "-"
    if "핵심" in role_str:
        bg_color, border_color = "#7c3aed", "#a78bfa"
    elif "주전" in role_str:
        bg_color, border_color = "#ef4444", "#f87171"
    elif "로테이션" in role_str:
        bg_color, border_color = "#2563eb", "#60a5fa"
    elif "백업" in role_str:
        bg_color, border_color = "#475569", "#94a3b8"
    elif "유망주" in role_str:
        bg_color, border_color = "#10b981", "#34d399"
    else:
        bg_color, border_color = "#64748b", "#94a3b8"

    return (
        f"<span style='background-color: {bg_color}; color: #ffffff; "
        f"padding: 2px 7px; border-radius: 4px; font-size: 10px; "
        f"font-weight: bold; display: inline-block; margin-top: 3px; border: 1px solid {border_color};'>{role_str}</span>"
    )


def generate_cafe_dark_infographic(team_name, league_title, confirmed_list, doubt_list, logo_src=""):
    all_players = confirmed_list + doubt_list
    total_out = len(all_players)

    key_out = 0
    total_goals = 0
    total_assists = 0
    for p in all_players:
        r_str = str(p.get("역할", ""))
        if "주전" in r_str or "핵심" in r_str:
            key_out += 1
        try:
            total_goals += int(float(str(p.get("골", 0) or 0)))
        except Exception:
            pass
        try:
            total_assists += int(float(str(p.get("도움", 0) or 0)))
        except Exception:
            pass

    if logo_src:
        logo_box_html = f"""
        <div style="width: 68px; height: 68px; background: #0f172a; border: 2px solid #38bdf8; border-radius: 16px; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 15px rgba(56, 189, 248, 0.25); padding: 6px; box-sizing: border-box; flex-shrink: 0;">
            <img class="auto-transparent-logo" src="{logo_src}" style="max-width: 54px; max-height: 54px; object-fit: contain; display: block; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.6));" />
        </div>
        """
    else:
        logo_box_html = """
        <div style="width: 68px; height: 68px; background: #0f172a; border: 2px solid #38bdf8; border-radius: 16px; display: flex; align-items: center; justify-content: center; font-size: 30px; flex-shrink: 0;">
            🛡️
        </div>
        """

    def get_pos_chip(pos):
        p_str = str(pos).strip().upper()
        if p_str == "FW":
            c = "#f43f5e"
        elif p_str == "MF":
            c = "#38bdf8"
        elif p_str == "DF":
            c = "#10b981"
        else:
            c = "#f59e0b"
        return f"<span style='background: rgba(15,23,42,0.8); color: {c}; border: 1px solid {c}; padding: 2px 7px; border-radius: 5px; font-size: 11px; font-weight: 800; letter-spacing: 0.5px;'>{p_str}</span>"

    html = f"""
    <div style="width: 100%; max-width: 650px; margin: 0 auto; background-color: #0b1120; background-image: radial-gradient(rgba(56, 189, 248, 0.08) 1px, transparent 1px); background-size: 18px 18px; border: 1px solid #1e293b; border-radius: 18px; padding: 22px; box-sizing: border-box; font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif; color: #f8fafc; box-shadow: 0 12px 30px rgba(0,0,0,0.5);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
            <div style="display: flex; gap: 8px; align-items: center;">
                <span style="background: linear-gradient(90deg, #dc2626, #ef4444); color: #ffffff; font-size: 11px; font-weight: 800; padding: 4px 12px; border-radius: 999px; letter-spacing: 0.5px;">SQUAD INJURY REPORT</span>
                <span style="background: #131c31; border: 1px solid #334155; color: #cbd5e1; font-size: 11px; font-weight: bold; padding: 4px 12px; border-radius: 999px;">{league_title}</span>
            </div>
            <div style="background: #131c31; border: 1px solid #1e293b; color: #38bdf8; font-size: 11px; font-weight: bold; padding: 4px 12px; border-radius: 999px;">
                ⚡ 전력 누수 분석
            </div>
        </div>

        <div style="background: linear-gradient(135deg, #111827 0%, #1e293b 100%); border: 1px solid #334155; border-radius: 14px; padding: 18px 20px; display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px;">
            <div style="display: flex; align-items: center; gap: 16px;">
                {logo_box_html}
                <div>
                    <div style="font-size: 11px; font-weight: 800; color: #38bdf8; letter-spacing: 1.2px;">OFFICIAL ABSENCE & GTD STATUS</div>
                    <div style="font-size: 25px; font-weight: 900; color: #ffffff; margin-top: 2px; letter-spacing: -0.5px;">{team_name}</div>
                    <div style="display: flex; gap: 6px; margin-top: 6px;">
                        <span style="background: #0f172a; border: 1px solid #334155; color: #94a3b8; font-size: 11px; padding: 2px 8px; border-radius: 6px;">📋 기준: {league_title}</span>
                    </div>
                </div>
            </div>
            <div style="text-align: right;">
                <div style="width: 64px; height: 64px; border-radius: 50%; border: 4px solid {'#ef4444' if total_out > 0 else '#10b981'}; display: flex; flex-direction: column; align-items: center; justify-content: center; background: #0b1120; box-shadow: 0 0 12px {'rgba(239,68,68,0.3)' if total_out > 0 else 'rgba(16,185,129,0.3)'};">
                    <div style="font-size: 18px; font-weight: 900; color: #ffffff; line-height: 1;">{total_out}명</div>
                    <div style="font-size: 9px; color: #94a3b8; margin-top: 3px; font-weight: bold;">결장/의심</div>
                </div>
            </div>
        </div>

        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 18px;">
            <div style="background: #111827; border: 1px solid #1e293b; border-top: 2px solid #f8fafc; border-radius: 10px; padding: 10px 8px; text-align: center;">
                <div style="font-size: 10px; color: #94a3b8; font-weight: bold;">총 이탈 인원</div>
                <div style="font-size: 18px; font-weight: 900; color: #ffffff; margin-top: 4px;">{total_out}명</div>
                <div style="font-size: 9px; color: #64748b; margin-top: 2px;">확정 {len(confirmed_list)} · 의심 {len(doubt_list)}</div>
            </div>
            <div style="background: #111827; border: 1px solid #1e293b; border-top: 2px solid #ef4444; border-radius: 10px; padding: 10px 8px; text-align: center;">
                <div style="font-size: 10px; color: #fca5a5; font-weight: bold;">핵심·주전 이탈</div>
                <div style="font-size: 18px; font-weight: 900; color: #ef4444; margin-top: 4px;">{key_out}명</div>
                <div style="font-size: 9px; color: #64748b; margin-top: 2px;">주전급 전력 누수</div>
            </div>
            <div style="background: #111827; border: 1px solid #1e293b; border-top: 2px solid #10b981; border-radius: 10px; padding: 10px 8px; text-align: center;">
                <div style="font-size: 10px; color: #6ee7b7; font-weight: bold;">결장자 합산 스탯</div>
                <div style="font-size: 16px; font-weight: 900; color: #10b981; margin-top: 5px;">{total_goals}골 {total_assists}도움</div>
                <div style="font-size: 9px; color: #64748b; margin-top: 2px;">공격포인트 공백</div>
            </div>
            <div style="background: #111827; border: 1px solid #1e293b; border-top: 2px solid #f59e0b; border-radius: 10px; padding: 10px 8px; text-align: center;">
                <div style="font-size: 10px; color: #fcd34d; font-weight: bold;">결장 의심 (GTD)</div>
                <div style="font-size: 18px; font-weight: 900; color: #f59e0b; margin-top: 4px;">{len(doubt_list)}명</div>
                <div style="font-size: 9px; color: #64748b; margin-top: 2px;">라인업 직전 확인</div>
            </div>
        </div>
    """

    if not confirmed_list and not doubt_list:
        html += """
        <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.4); border-radius: 12px; padding: 24px; text-align: center;">
            <div style="font-size: 16px; font-weight: 800; color: #34d399;">✅ 현재 등록된 부상 및 징계 결장자가 없습니다.</div>
            <div style="font-size: 12px; color: #a7f3d0; margin-top: 6px;">스쿼드 100% 가동 가능 (Full Strength Squad 👑)</div>
        </div>
        """

    if confirmed_list:
        html += """
        <div style="background: #111827; border: 1px solid #1e293b; border-radius: 12px; padding: 14px; margin-bottom: 14px;">
            <div style="font-size: 13px; font-weight: 800; color: #f87171; margin-bottom: 10px;">🔴 결장 확정 명단 (CONFIRMED OUT)</div>
        """
        for p in confirmed_list:
            kr = p.get("선수한글명", "")
            en = p.get("선수영문명", "")
            main_name = kr if kr else en
            sub_name = en if (kr and en) else ""
            pos = p.get("포지션", "MF")
            role = p.get("역할", "-")
            start = p.get("선발", 0)
            sub = p.get("교체", 0)
            goals = p.get("골", 0)
            assists = p.get("도움", 0)
            reason = p.get("결장사유", p.get("사유", "부상"))
            note = p.get("특이사항", "-")
            note_html = f"<div style='font-size: 10px; color: #94a3b8; margin-top: 3px;'>({note})</div>" if note != "-" else ""

            pos_chip = get_pos_chip(pos)
            role_badge = get_role_badge_html_dark(role)

            html += f"""
            <div style="background: #192338; border: 1px solid #263554; border-left: 4px solid #ef4444; border-radius: 8px; padding: 10px 12px; margin-bottom: 8px; display: flex; align-items: center; justify-content: space-between;">
                <div style="flex: 1.3; min-width: 0; padding-right: 8px;">
                    <div style="font-size: 14px; font-weight: 800; color: #ffffff;">{main_name}</div>
                    <div style="font-size: 10px; color: #94a3b8; margin-top: 1px;">{sub_name}</div>
                </div>
                <div style="flex: 0.9; text-align: center;">
                    {pos_chip}<br>{role_badge}
                </div>
                <div style="flex: 1.2; text-align: center; background: #0f172a; border: 1px solid #1e293b; border-radius: 6px; padding: 5px 6px; margin: 0 8px;">
                    <div style="font-size: 11px; color: #cbd5e1;">{start}선발 · {sub}교체</div>
                    <div style="font-size: 12px; font-weight: 800; color: #34d399; margin-top: 2px;">⚽ {goals}골 · 🎯 {assists}도움</div>
                </div>
                <div style="flex: 1.0; text-align: right;">
                    <span style="background: rgba(239, 68, 68, 0.18); border: 1px solid #ef4444; color: #fca5a5; font-size: 11px; font-weight: 800; padding: 3px 8px; border-radius: 6px; display: inline-block;">🚨 {reason}</span>
                    {note_html}
                </div>
            </div>
            """
        html += "</div>"

    if doubt_list:
        html += """
        <div style="background: #111827; border: 1px solid #1e293b; border-radius: 12px; padding: 14px;">
            <div style="font-size: 13px; font-weight: 800; color: #fbbf24; margin-bottom: 10px;">🟡 결장 의심 명단 (QUESTIONABLE / GTD)</div>
        """
        for p in doubt_list:
            kr = p.get("선수한글명", "")
            en = p.get("선수영문명", "")
            main_name = kr if kr else en
            sub_name = en if (kr and en) else ""
            pos = p.get("포지션", "MF")
            role = p.get("역할", "-")
            start = p.get("선발", 0)
            sub = p.get("교체", 0)
            goals = p.get("골", 0)
            assists = p.get("도움", 0)
            reason = p.get("결장사유", p.get("사유", "결장의심"))
            note = p.get("특이사항", "-")
            note_html = f"<div style='font-size: 10px; color: #94a3b8; margin-top: 3px;'>({note})</div>" if note != "-" else ""

            pos_chip = get_pos_chip(pos)
            role_badge = get_role_badge_html_dark(role)

            html += f"""
            <div style="background: #192338; border: 1px solid #263554; border-left: 4px solid #f59e0b; border-radius: 8px; padding: 10px 12px; margin-bottom: 8px; display: flex; align-items: center; justify-content: space-between;">
                <div style="flex: 1.3; min-width: 0; padding-right: 8px;">
                    <div style="font-size: 14px; font-weight: 800; color: #ffffff;">{main_name}</div>
                    <div style="font-size: 10px; color: #94a3b8; margin-top: 1px;">{sub_name}</div>
                </div>
                <div style="flex: 0.9; text-align: center;">
                    {pos_chip}<br>{role_badge}
                </div>
                <div style="flex: 1.2; text-align: center; background: #0f172a; border: 1px solid #1e293b; border-radius: 6px; padding: 5px 6px; margin: 0 8px;">
                    <div style="font-size: 11px; color: #cbd5e1;">{start}선발 · {sub}교체</div>
                    <div style="font-size: 12px; font-weight: 800; color: #34d399; margin-top: 2px;">⚽ {goals}골 · 🎯 {assists}도움</div>
                </div>
                <div style="flex: 1.0; text-align: right;">
                    <span style="background: rgba(245, 158, 11, 0.18); border: 1px solid #f59e0b; color: #fde68a; font-size: 11px; font-weight: 800; padding: 3px 8px; border-radius: 6px; display: inline-block;">⚠️ {reason}</span>
                    {note_html}
                </div>
            </div>
            """
        html += "</div>"

    html += "</div>"
    return html


def render_cafe_image_component(html_content, component_id, height=680, team_name="팀"):
    safe_team_name = json.dumps(f"{team_name}_결장자리포트_다크.png")
    wrapper_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
        <style>
            body {{ margin: 0; padding: 10px; font-family: 'Malgun Gothic', sans-serif; background-color: transparent; }}
            .btn-group {{ display: flex; gap: 10px; margin-bottom: 14px; }}
            .action-btn {{ flex: 1; color: #ffffff; font-size: 15px; font-weight: bold; padding: 13px 12px; border: none; border-radius: 8px; cursor: pointer; box-shadow: 0 4px 6px rgba(0,0,0,0.15); }}
            .btn-img-copy {{ background: linear-gradient(90deg, #2563eb, #3b82f6); }}
            .btn-img-copy:hover {{ background: linear-gradient(90deg, #1d4ed8, #2563eb); }}
            .btn-img-down {{ flex: 0.35; background-color: #334155; }}
            .btn-img-down:hover {{ background-color: #1e293b; }}
            .preview-box {{ background-color: #060911; border: 1px solid #1e293b; border-radius: 14px; padding: 18px; overflow-x: auto; display: flex; justify-content: center; }}
            #cafe-capture-area {{ display: inline-block; width: 100%; max-width: 650px; }}
        </style>
    </head>
    <body>
        <div class="btn-group">
            <button class="action-btn btn-img-copy" id="cafeImgCopyBtn" onclick="copyCafeImage()">
                📸 [{team_name}] 고화질 다크 이미지 카드 원클릭 복사 (Ctrl+V)
            </button>
            <button class="action-btn btn-img-down" onclick="downloadCafeImage()">
                📥 PNG 저장
            </button>
        </div>
        <div class="preview-box">
            <div id="cafe-capture-area">{html_content}</div>
        </div>
        <script>
            function removeOuterWhiteBackground() {{
                const imgs = document.querySelectorAll('img.auto-transparent-logo');
                imgs.forEach(img => {{
                    const process = () => {{
                        if (img.dataset.processed === "true") return;
                        const w = img.naturalWidth || img.width;
                        const h = img.naturalHeight || img.height;
                        if (!w || !h) return;

                        const canvas = document.createElement('canvas');
                        canvas.width = w;
                        canvas.height = h;
                        const ctx = canvas.getContext('2d');
                        ctx.drawImage(img, 0, 0, w, h);

                        const imgData = ctx.getImageData(0, 0, w, h);
                        const data = imgData.data;
                        const visited = new Uint8Array(w * h);
                        const queue = [];

                        // 흰색 + 가짜 체크무늬 배경 제거 (로고 중앙부 흰색 100% 보호)
                        const isWhiteBg = (idx) => {{
                            const cx = idx % w;
                            const cy = (idx / w) | 0;
                            if (cx > w * 0.26 && cx < w * 0.74 && cy > h * 0.26 && cy < h * 0.74) {{
                                return false;
                            }}
                            const p = idx * 4;
                            const r = data[p], g = data[p + 1], b = data[p + 2], a = data[p + 3];
                            const maxC = Math.max(r, g, b), minC = Math.min(r, g, b);
                            return a > 0 && minC >= 195 && (maxC - minC) <= 14;
                        }};

                        for (let x = 0; x < w; x++) {{
                            let topIdx = x;
                            let botIdx = (h - 1) * w + x;
                            if (isWhiteBg(topIdx)) {{ visited[topIdx] = 1; queue.push(topIdx); }}
                            if (isWhiteBg(botIdx)) {{ visited[botIdx] = 1; queue.push(botIdx); }}
                        }}
                        for (let y = 0; y < h; y++) {{
                            let leftIdx = y * w;
                            let rightIdx = y * w + (w - 1);
                            if (!visited[leftIdx] && isWhiteBg(leftIdx)) {{ visited[leftIdx] = 1; queue.push(leftIdx); }}
                            if (!visited[rightIdx] && isWhiteBg(rightIdx)) {{ visited[rightIdx] = 1; queue.push(rightIdx); }}
                        }}

                        let head = 0;
                        while (head < queue.length) {{
                            const curr = queue[head++];
                            data[curr * 4 + 3] = 0;

                            const cx = curr % w;
                            const cy = (curr / w) | 0;

                            if (cx > 0) {{
                                const n = curr - 1;
                                if (!visited[n] && isWhiteBg(n)) {{ visited[n] = 1; queue.push(n); }}
                            }}
                            if (cx < w - 1) {{
                                const n = curr + 1;
                                if (!visited[n] && isWhiteBg(n)) {{ visited[n] = 1; queue.push(n); }}
                            }}
                            if (cy > 0) {{
                                const n = curr - w;
                                if (!visited[n] && isWhiteBg(n)) {{ visited[n] = 1; queue.push(n); }}
                            }}
                            if (cy < h - 1) {{
                                const n = curr + w;
                                if (!visited[n] && isWhiteBg(n)) {{ visited[n] = 1; queue.push(n); }}
                            }}
                        }}

                        for (let y = 1; y < h - 1; y++) {{
                            for (let x = 1; x < w - 1; x++) {{
                                const idx = y * w + x;
                                if (!visited[idx] && data[idx * 4 + 3] > 0) {{
                                    if (visited[idx - 1] || visited[idx + 1] || visited[idx - w] || visited[idx + w]) {{
                                        const r = data[idx * 4], g = data[idx * 4 + 1], b = data[idx * 4 + 2];
                                        if (r >= 205 && g >= 205 && b >= 205) {{
                                            data[idx * 4 + 3] = 90;
                                        }}
                                    }}
                                }}
                            }}
                        }}

                        ctx.putImageData(imgData, 0, 0);
                        img.dataset.processed = "true";
                        img.src = canvas.toDataURL('image/png');
                    }};

                    if (img.complete) {{
                        process();
                    }} else {{
                        img.onload = process;
                    }}
                }});
            }}

            window.addEventListener('DOMContentLoaded', removeOuterWhiteBackground);
            setTimeout(removeOuterWhiteBackground, 150);

            async function copyCafeImage() {{
                const btn = document.getElementById('cafeImgCopyBtn');
                const origText = btn.innerText;
                btn.innerText = '⏳ 고화질 다크 이미지 렌더링 중...';
                try {{
                    const target = document.getElementById('cafe-capture-area');
                    const canvas = await html2canvas(target, {{ scale: 2, useCORS: true, backgroundColor: '#0b1120' }});
                    canvas.toBlob(async (blob) => {{
                        try {{
                            const item = new ClipboardItem({{ 'image/png': blob }});
                            await navigator.clipboard.write([item]);
                            btn.innerText = origText;
                            alert('🎉 배경이 투명화된 고화질 다크 스카우팅 카드가 복사되었습니다!\\n카페나 블로그 글쓰기 창에서 [Ctrl + V]를 누르세요.');
                        }} catch (err) {{
                            btn.innerText = origText;
                            alert('클립보드 권한이 제한되었습니다. 우측의 [📥 PNG 저장] 버튼을 이용해 주세요.');
                        }}
                    }}, 'image/png');
                }} catch (e) {{
                    btn.innerText = origText;
                    alert('이미지 변환 중 오류 발생: ' + e);
                }}
            }}

            async function downloadCafeImage() {{
                const target = document.getElementById('cafe-capture-area');
                const canvas = await html2canvas(target, {{ scale: 2, useCORS: true, backgroundColor: '#0b1120' }});
                const link = document.createElement('a');
                link.download = {safe_team_name};
                link.href = canvas.toDataURL('image/png');
                link.click();
            }}
        </script>
    </body>
    </html>
    """
    components.html(wrapper_html, height=height, scrolling=True)
    # =========================================================
# === [PART 2] 전체 ZIP 엔진 / 사이드바 / 유틸리티 / 퇴장 레이더 ===
# =========================================================
def render_cafe_bulk_zip_component(team_html_pairs, component_id, height=85):
    """여러 팀의 다크 카드를 숨겨진 영역에서 렌더링 후 하나의 ZIP 파일로 일괄 다운로드"""
    cards_html = ""
    team_names_js = []
    for idx, (t_name, html_str) in enumerate(team_html_pairs):
        team_names_js.append(t_name)
        cards_html += f'<div id="zip-card-{idx}" style="width: 650px; background: #0b1120; margin-bottom: 20px;">{html_str}</div>'

    safe_names_json = json.dumps(team_names_js, ensure_ascii=False)
    wrapper_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
        <style>
            body {{ margin: 0; padding: 6px 0; font-family: 'Malgun Gothic', sans-serif; background: transparent; }}
            .zip-btn {{
                width: 100%; background: linear-gradient(90deg, #0f766e, #10b981); color: #ffffff;
                font-size: 15px; font-weight: bold; padding: 14px; border: none; border-radius: 10px;
                cursor: pointer; box-shadow: 0 4px 10px rgba(16,185,129,0.25);
            }}
            .zip-btn:hover {{ background: linear-gradient(90deg, #115e59, #059669); }}
            .zip-btn:disabled {{ background: #475569; cursor: wait; }}
            #hidden-stage {{ position: fixed; left: -9999px; top: 0; width: 650px; }}
        </style>
    </head>
    <body>
        <button class="zip-btn" id="bulkZipBtn" onclick="downloadAllZip()">
            📦 작업 바구니 전체 ({len(team_html_pairs)}개 팀) 다크 카드 PNG 한 번에 ZIP 다운로드
        </button>
        <div id="hidden-stage">{cards_html}</div>
        <script>
            function removeWhiteBgInStage() {{
                const imgs = document.querySelectorAll('#hidden-stage img.auto-transparent-logo');
                imgs.forEach(img => {{
                    const process = () => {{
                        if (img.dataset.processed === "true") return;
                        const w = img.naturalWidth || img.width;
                        const h = img.naturalHeight || img.height;
                        if (!w || !h) return;
                        const canvas = document.createElement('canvas');
                        canvas.width = w; canvas.height = h;
                        const ctx = canvas.getContext('2d');
                        ctx.drawImage(img, 0, 0, w, h);
                        const imgData = ctx.getImageData(0, 0, w, h);
                        const data = imgData.data;
                        const visited = new Uint8Array(w * h);
                        const queue = [];

                        // 흰색 + 가짜 체크무늬 배경 제거 (로고 중앙부 흰색 100% 보호)
                        const isWhiteBg = (idx) => {{
                            const cx = idx % w;
                            const cy = (idx / w) | 0;
                            if (cx > w * 0.26 && cx < w * 0.74 && cy > h * 0.26 && cy < h * 0.74) {{
                                return false;
                            }}
                            const p = idx * 4;
                            const r = data[p], g = data[p + 1], b = data[p + 2], a = data[p + 3];
                            const maxC = Math.max(r, g, b), minC = Math.min(r, g, b);
                            return a > 0 && minC >= 195 && (maxC - minC) <= 14;
                        }};

                        for (let x = 0; x < w; x++) {{
                            if (isWhiteBg(x)) {{ visited[x] = 1; queue.push(x); }}
                            let b = (h - 1) * w + x;
                            if (isWhiteBg(b)) {{ visited[b] = 1; queue.push(b); }}
                        }}
                        for (let y = 0; y < h; y++) {{
                            let l = y * w, r = y * w + (w - 1);
                            if (!visited[l] && isWhiteBg(l)) {{ visited[l] = 1; queue.push(l); }}
                            if (!visited[r] && isWhiteBg(r)) {{ visited[r] = 1; queue.push(r); }}
                        }}
                        let head = 0;
                        while (head < queue.length) {{
                            const curr = queue[head++];
                            data[curr * 4 + 3] = 0;
                            const cx = curr % w, cy = (curr / w) | 0;
                            if (cx > 0 && !visited[curr-1] && isWhiteBg(curr-1)) {{ visited[curr-1] = 1; queue.push(curr-1); }}
                            if (cx < w-1 && !visited[curr+1] && isWhiteBg(curr+1)) {{ visited[curr+1] = 1; queue.push(curr+1); }}
                            if (cy > 0 && !visited[curr-w] && isWhiteBg(curr-w)) {{ visited[curr-w] = 1; queue.push(curr-w); }}
                            if (cy < h-1 && !visited[curr+w] && isWhiteBg(curr+w)) {{ visited[curr+w] = 1; queue.push(curr+w); }}
                        }}
                        ctx.putImageData(imgData, 0, 0);
                        img.dataset.processed = "true";
                        img.src = canvas.toDataURL('image/png');
                    }};
                    if (img.complete) process(); else img.onload = process;
                }});
            }}
            window.addEventListener('DOMContentLoaded', removeWhiteBgInStage);
            setTimeout(removeWhiteBgInStage, 200);

            async function downloadAllZip() {{
                const btn = document.getElementById('bulkZipBtn');
                const origText = btn.innerText;
                const names = {safe_names_json};
                btn.disabled = true;
                try {{
                    const zip = new JSZip();
                    for (let i = 0; i < names.length; i++) {{
                        btn.innerText = `⏳ 이미지 생성 중... (${{i + 1}} / ${{names.length}}) - ${{names[i]}}`;
                        const el = document.getElementById(`zip-card-${{i}}`);
                        const canvas = await html2canvas(el, {{ scale: 2, useCORS: true, backgroundColor: '#0b1120' }});
                        const dataUrl = canvas.toDataURL('image/png').split(',')[1];
                        zip.file(`${{i + 1}}_${{names[i]}}_결장자리포트.png`, dataUrl, {{ base64: true }});
                    }}
                    btn.innerText = '📦 ZIP 파일 압축 중...';
                    const blob = await zip.generateAsync({{ type: 'blob' }});
                    const link = document.createElement('a');
                    link.download = '결장자리포트_일괄다운로드.zip';
                    link.href = URL.createObjectURL(blob);
                    link.click();
                    btn.innerText = '✅ ZIP 다운로드 완료! (다시 받으려면 클릭)';
                }} catch (e) {{
                    alert('ZIP 생성 중 오류: ' + e);
                    btn.innerText = origText;
                }} finally {{
                    btn.disabled = false;
                }}
            }}
        </script>
    </body>
    </html>
    """
    components.html(wrapper_html, height=height, scrolling=False)


# 페이지 설정 및 사이드바
st.set_page_config(
    page_title="축구 결장자 & 징계 관리 전용 앱",
    page_icon="🚑",
    layout="wide"
)

st.sidebar.markdown("### ⚙️ 데이터베이스 & 로고 설정")
spreadsheet_id = st.sidebar.text_input(
    "구글 시트 Spreadsheet ID",
    value="1-b-QusmoSnsvMhToNFe1B1IK7dJUKjjANs89y5ZekAQ",
    type="default"
)

DEFAULT_LOGO_FOLDER = "https://drive.google.com/drive/folders/1jhKbgnrWEK3t0rQuP9OYTryYrI56Ujye?usp=drive_link"
logo_folder_input = st.sidebar.text_input(
    "📁 구단 로고 폴더 ID (또는 폴더 링크)",
    value=DEFAULT_LOGO_FOLDER,
    placeholder="비워두면 드라이브 전체 로고 자동 인식",
    help="구글 드라이브 축구구단_로고 폴더 링크가 기본으로 등록되어 있습니다."
)

injury_sheet_name = "부상자명단"
stats_sheet_name = "경기내용"

with st.spinner("구글 시트 및 드라이브 로고 데이터를 불러오는 중..."):
    df_injuries = load_sheet_data(injury_sheet_name, spreadsheet_id)
    df_stats_red = load_sheet_data(stats_sheet_name, spreadsheet_id)
    logo_map = load_drive_logo_map(logo_folder_input)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🛡️ 구단 로고 연동 상태")
st.sidebar.success(f"현재 드라이브 로고: **총 {len(logo_map)}개** 파일 적용됨")

if st.sidebar.button("🔄 새 로고 파일 새로고침", use_container_width=True, help="구글 드라이브에 새 한글팀명 로고를 추가했을 때 누르면 즉시 반영됩니다."):
    load_drive_logo_map.clear()
    get_logo_base64_src.clear()
    st.rerun()

st.title("🚑 팀별 부상자/결장자 명단 및 일괄 리포트 (매치업/멀티 지원)")
st.markdown("---")

if not spreadsheet_id:
    st.warning("⚠️ 왼쪽 사이드바에 구글 시트의 Spreadsheet ID를 입력해 주세요!")
    st.stop()


# 공통 유틸리티 함수
def extract_month_day(date_str):
    if not date_str or not str(date_str).strip():
        return None
    s = str(date_str).strip()
    digits = re.findall(r"\d+", s)
    if len(digits) >= 3:
        return int(digits[1]) * 100 + int(digits[2])
    elif len(digits) == 2:
        return int(digits[0]) * 100 + int(digits[1])
    return None


def find_team_logo_id(team_name, l_map):
    if not team_name or not l_map:
        return None
    t_clean = str(team_name).strip()
    if t_clean in l_map:
        return l_map[t_clean]
    t_nospace = t_clean.replace(" ", "")
    for k, fid in l_map.items():
        if k.replace(" ", "") == t_nospace:
            return fid
    return None


def get_team_injury_data(df, t_col, l_col, team_name, comp_name):
    """특정 팀 & 대회 기준 결장 확정/의심 명단과 필터링된 DataFrame 반환"""
    if df.empty or not t_col:
        return pd.DataFrame(), [], []

    sub_df = df[df[t_col].astype(str).str.strip() == str(team_name).strip()]
    if comp_name != "전체 보기 (통합)" and l_col:
        sub_df = sub_df[sub_df[l_col].astype(str).str.strip() == str(comp_name).strip()]

    reason_col = None
    if not sub_df.empty:
        for c in sub_df.columns:
            if any(k in c for k in ["결장사유", "사유", "비고"]):
                reason_col = c
                break
        if reason_col is None and len(sub_df.columns) > 11:
            reason_col = sub_df.columns[11]

    confirmed, doubt = [], []
    if not sub_df.empty and reason_col and reason_col in sub_df.columns:
        for _, p_row in sub_df.iterrows():
            p_dict = p_row.to_dict()
            val_reason = str(p_dict.get(reason_col, "")).strip()
            if "의심" in val_reason or "GTD" in val_reason:
                doubt.append(p_dict)
            else:
                confirmed.append(p_dict)
    elif not sub_df.empty:
        confirmed = sub_df.to_dict("records")

    return sub_df, confirmed, doubt


# 1. 퇴장 발생 경기 자동 추적 레이더
lg_col_name = "리그명" if not df_stats_red.empty and "리그명" in df_stats_red.columns else (df_stats_red.columns[1] if not df_stats_red.empty and len(df_stats_red.columns) > 1 else "리그명")

with st.expander("🚨 [기간 및 리그별 퇴장 발생 경기 자동 추적 레이더] (놓친 징계 선수 찾기)", expanded=False):
    st.caption("10번 '경기내용' 시트에 기록된 경기 중 퇴장(레드카드)이 발생한 매치업을 기간 및 리그별로 자동 추출합니다.")

    date_col_name = None
    if not df_stats_red.empty:
        for c_cand in ["경기날짜", "날짜", "일자", "경기일자", "Date"]:
            if c_cand in df_stats_red.columns:
                date_col_name = c_cand
                break
        if date_col_name is None and len(df_stats_red.columns) > 2:
            date_col_name = df_stats_red.columns[2]

    all_stat_leagues = ["전체 리그"]
    if not df_stats_red.empty and lg_col_name in df_stats_red.columns:
        all_stat_leagues += sorted([str(x).strip() for x in df_stats_red[lg_col_name].dropna().unique().tolist() if str(x).strip()])

    c_rc1, c_rc2, c_rc3 = st.columns([1, 1, 1])
    sel_rc_league = c_rc1.selectbox("조회할 리그", all_stat_leagues, key="rc_filter_league")
    rc_date_from = c_rc2.text_input("시작 날짜 필터 (포함)", placeholder="예: 08.21 또는 25.08.21", key="rc_date_from")
    rc_date_to = c_rc3.text_input("종료 날짜 필터 (포함)", placeholder="예: 08.29 또는 25.08.29", key="rc_date_to")

    val_from = extract_month_day(rc_date_from)
    val_to = extract_month_day(rc_date_to)

    if not df_stats_red.empty and "퇴장_홈" in df_stats_red.columns and "퇴장_원" in df_stats_red.columns:
        def to_num_rc(val):
            try:
                return float(str(val).replace("%", "").strip())
            except Exception:
                return 0.0

        red_card_records = []
        for _, r in df_stats_red.iterrows():
            r_league = str(r.get(lg_col_name, "")).strip()
            r_date_raw = str(r.get(date_col_name, "")).strip() if date_col_name else ""
            r_date_val = extract_month_day(r_date_raw)

            r_home = str(r.get("홈팀", "")).strip()
            r_away = str(r.get("원정팀", "")).strip()

            rc_h = to_num_rc(r.get("퇴장_홈", 0))
            rc_a = to_num_rc(r.get("퇴장_원", 0))

            if sel_rc_league != "전체 리그" and r_league.upper() != sel_rc_league.upper():
                continue
            if val_from is not None and r_date_val is not None:
                if r_date_val < val_from:
                    continue
            elif rc_date_from.strip() and r_date_raw < rc_date_from.strip():
                continue
            if val_to is not None and r_date_val is not None:
                if r_date_val > val_to:
                    continue
            elif rc_date_to.strip() and r_date_raw > rc_date_to.strip():
                continue

            if rc_h > 0 or rc_a > 0:
                red_teams = []
                if rc_h > 0:
                    red_teams.append(f"🔴 홈팀 [{r_home}] ({int(rc_h)}명 퇴장)")
                if rc_a > 0:
                    red_teams.append(f"🔴 원정팀 [{r_away}] ({int(rc_a)}명 퇴장)")

                red_card_records.append({
                    "경기날짜": r_date_raw if r_date_raw else "-",
                    "리그": r_league,
                    "매치업": f"{r_home} vs {r_away}",
                    "🚨 퇴장 발생 팀": " / ".join(red_teams),
                    "홈 퇴장": int(rc_h),
                    "원정 퇴장": int(rc_a)
                })

        if red_card_records:
            st.error(f"🚨 선택하신 조건에서 **총 {len(red_card_records)}건의 퇴장 발생 경기**가 발견되었습니다!")
            st.dataframe(pd.DataFrame(red_card_records), use_container_width=True, hide_index=True)
        else:
            st.success("✅ 선택하신 기간 및 리그 조건에서 퇴장(레드카드)이 발생한 경기가 없습니다.")
    else:
        st.info("💡 '경기내용' 시트에 퇴장 기록 데이터가 없습니다.")

st.markdown("---")
# =========================================================
# === [PART 3] 리그 우선 필터 / 바구니 / 선수 관리 & 사진 스캔 ===
# =========================================================
import urllib.request
import urllib.parse
import urllib.error
import base64
import unicodedata
import hashlib
import concurrent.futures


def get_col_name(df, candidates, fallback_idx):
    if df.empty:
        return None
    for c in candidates:
        if c in df.columns:
            return c
    if len(df.columns) > fallback_idx:
        return df.columns[fallback_idx]
    return None


def get_default_gemini_key():
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        return ""


def clean_team_name(name_str):
    """팀명 저장 시 앞뒤 공백 및 실수로 들어간 특수기호(별표 등) 자동 제거"""
    cleaned = re.sub(r"[⭐★☆🛡️⚪]", "", str(name_str))
    return cleaned.strip()


def normalize_en_name(name_str):
    """악센트·특수문자·대소문자 차이를 무시하고 영문 선수명을 비교하기 위한 정규화"""
    s = str(name_str or "").strip().lower()
    char_map = str.maketrans({"đ": "d", "ł": "l", "ø": "o", "ß": "ss", "æ": "ae", "œ": "oe"})
    s = s.translate(char_map)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^a-z0-9\s]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def safe_int(val):
    try:
        return int(float(str(val).strip() or 0))
    except Exception:
        return 0


def match_known_team(raw_name, known_teams):
    """추출된 팀명을 등록된 팀명 목록과 비교(공백/대소문자 무시)"""
    cleaned = clean_team_name(raw_name)
    if not cleaned:
        return "", False
    if cleaned in known_teams:
        return cleaned, True
    compact = re.sub(r"\s+", "", cleaned).lower()
    for kt in known_teams:
        if re.sub(r"\s+", "", str(kt)).lower() == compact:
            return kt, True
    return cleaned, False


def list_supported_gemini_models(api_key):
    """현재 API 키에서 generateContent를 지원하는 gemini 모델 목록 조회 및 우선순위 정렬"""
    key = str(api_key or "").strip()
    if not key:
        return []

    raw_models = []
    page_token = ""
    for _ in range(3):
        qs = {"pageSize": "100"}
        if page_token:
            qs["pageToken"] = page_token
        url = f"https://generativelanguage.googleapis.com/v1beta/models?{urllib.parse.urlencode(qs)}"
        req = urllib.request.Request(url, headers={"x-goog-api-key": key}, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as he:
            err_body = he.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"모델 목록 조회 오류 ({he.code}): {err_body[:300]}")
        raw_models.extend(data.get("models", []))
        page_token = data.get("nextPageToken", "")
        if not page_token:
            break

    exclude_words = [
        "embedding", "aqa", "imagen", "veo", "tts", "audio",
        "live", "robotics", "computer-use", "deep-research",
        "customtools", "whisper", "transcribe", "lyria", "learnlm",
        "-image", "image-generation", "image-preview", "gemma",
        "native-audio", "dialog", "bisect"
    ]

    candidates = []
    for m in raw_models:
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" not in methods:
            continue
        full_name = str(m.get("name", "")).strip()
        short_name = full_name.replace("models/", "").strip()
        lname = short_name.lower()
        if not lname.startswith("gemini-"):
            continue
        if any(w in lname for w in exclude_words):
            continue
        candidates.append(short_name)

    candidates = list(dict.fromkeys(candidates))

    def _model_rank(name):
        ln = name.lower()
        m_ver = re.search(r"gemini-(\d+(?:\.\d+)?)", ln)
        ver = float(m_ver.group(1)) if m_ver else 0.0
        is_latest_alias = 1 if "-latest" in ln else 0
        is_preview = 1 if any(t in ln for t in ["preview", "exp", "experimental", "beta"]) else 0
        is_thinking = 1 if "thinking" in ln else 0
        if "flash-lite" in ln:
            tier = 1
        elif "flash" in ln:
            tier = 0
        elif "pro" in ln:
            tier = 2
        else:
            tier = 3
        is_dated = 1 if re.search(r"-\d{2}-\d{2}$|-\d{3,4}$|-\d{8}$", ln) else 0
        return (is_preview, is_thinking, is_latest_alias, tier, -ver, is_dated, ln)

    candidates.sort(key=_model_rank)
    return candidates


def get_cached_gemini_models(api_key, force_refresh=False):
    """시트 저장 시 cache_data.clear()에 영향받지 않도록 session_state에 1시간 보관"""
    key = str(api_key or "").strip()
    if not key:
        return []
    key_tag = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
    cache = st.session_state.get("gemini_model_list_cache")
    now_ts = time.time()
    if (
        not force_refresh
        and isinstance(cache, dict)
        and cache.get("key_tag") == key_tag
        and (now_ts - cache.get("ts", 0)) < 3600
        and cache.get("models")
    ):
        return cache["models"]

    models = list_supported_gemini_models(key)
    st.session_state["gemini_model_list_cache"] = {
        "key_tag": key_tag,
        "ts": now_ts,
        "models": models
    }
    return models


def select_diverse_benchmark_candidates(models, limit=15):
    """특정 버전대만 쏠리지 않도록 2.5 / 3.x / 2.0 / flash-lite / pro를 고르게 선정"""
    if len(models) <= limit:
        return list(models)

    buckets = {
        "2.5_flash": [],
        "2.5_lite": [],
        "3_flash": [],
        "3_lite": [],
        "2.0_flash": [],
        "pro": [],
        "etc": []
    }
    for m in models:
        ln = m.lower()
        if "2.5" in ln and "flash-lite" in ln:
            buckets["2.5_lite"].append(m)
        elif "2.5" in ln and "flash" in ln:
            buckets["2.5_flash"].append(m)
        elif "gemini-3" in ln and "flash-lite" in ln:
            buckets["3_lite"].append(m)
        elif "gemini-3" in ln and "flash" in ln:
            buckets["3_flash"].append(m)
        elif "2.0" in ln and "flash" in ln:
            buckets["2.0_flash"].append(m)
        elif "pro" in ln:
            buckets["pro"].append(m)
        else:
            buckets["etc"].append(m)

    picked = []
    seen = set()
    order = ["2.5_flash", "2.5_lite", "3_flash", "3_lite", "2.0_flash", "pro", "etc"]
    idx = 0
    while len(picked) < limit:
        added_any = False
        for k in order:
            if idx < len(buckets[k]):
                cand = buckets[k][idx]
                if cand not in seen:
                    seen.add(cand)
                    picked.append(cand)
                    added_any = True
                    if len(picked) >= limit:
                        break
        if not added_any:
            break
        idx += 1
    return picked


def build_ordered_gemini_candidates(api_key, available_models=None):
    """자동/수동 설정과 최근 속도 측정 결과를 반영한 후보 모델 순서 생성"""
    models_for_call = list(available_models) if available_models else []
    if not models_for_call and api_key:
        try:
            models_for_call = get_cached_gemini_models(api_key, force_refresh=False)
        except Exception:
            models_for_call = []
    if not models_for_call and api_key:
        try:
            models_for_call = get_cached_gemini_models(api_key, force_refresh=True)
        except Exception:
            models_for_call = []

    if st.session_state.get("gemini_auto_mode", True):
        failed_set = set(st.session_state.get("gemini_failed_models", []))
        ordered_candidates = []
        if st.session_state.get("gemini_model_mem"):
            ordered_candidates.append(st.session_state.gemini_model_mem)
        if st.session_state.get("gemini_last_ok_model") and st.session_state.gemini_last_ok_model in models_for_call:
            ordered_candidates.append(st.session_state.gemini_last_ok_model)
        for m_ok in st.session_state.get("gemini_ok_models_order", []):
            if m_ok in models_for_call:
                ordered_candidates.append(m_ok)
        diverse_rest = select_diverse_benchmark_candidates(models_for_call, limit=15)
        for m_cand in diverse_rest + models_for_call:
            if m_cand not in failed_set:
                ordered_candidates.append(m_cand)
        for m_cand in models_for_call:
            if m_cand in failed_set:
                ordered_candidates.append(m_cand)
        return list(dict.fromkeys([m for m in ordered_candidates if str(m).strip()]))
    else:
        single = (
            st.session_state.get("gemini_model_mem")
            or st.session_state.get("gemini_last_ok_model")
            or (models_for_call[0] if models_for_call else "")
        )
        return [single] if single else []


def benchmark_gemini_models(api_key, candidate_models, max_test=15):
    """세대/등급별로 고르게 뽑은 후보 모델들의 응답 속도를 병렬 측정"""
    targets = select_diverse_benchmark_candidates(candidate_models, limit=max_test)
    payload = {
        "contents": [{"parts": [{"text": "Reply OK"}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 32}
    }
    body = json.dumps(payload).encode("utf-8")
    clean_key = api_key.strip()

    def _ping_one(m_name):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m_name}:generateContent"
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": clean_key
            },
            method="POST"
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                elapsed = time.perf_counter() - t0
                if data.get("candidates"):
                    return {"ok": True, "auth_err": "", "모델명": m_name, "상태": "✅ 정상", "속도(초)": round(elapsed, 2)}
                return {"ok": False, "auth_err": "", "모델명": m_name, "상태": "응답없음", "속도(초)": None}
        except urllib.error.HTTPError as he:
            if he.code in (401, 403):
                return {"ok": False, "auth_err": f"API 키 인증/권한 오류 ({he.code})", "모델명": m_name, "상태": f"인증오류 {he.code}", "속도(초)": None}
            return {"ok": False, "auth_err": "", "모델명": m_name, "상태": f"오류 {he.code}", "속도(초)": None}
        except Exception:
            return {"ok": False, "auth_err": "", "모델명": m_name, "상태": "지연/시간초과", "속도(초)": None}

    raw_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(6, max(1, len(targets)))) as ex:
        futs = [ex.submit(_ping_one, m) for m in targets]
        for f in futs:
            raw_results.append(f.result())

    for r in raw_results:
        if r["auth_err"]:
            raise RuntimeError(f"{r['auth_err']}. Gemini API 키를 확인해 주세요.")

    ok_items = [r for r in raw_results if r["ok"]]
    err_items = [r for r in raw_results if not r["ok"]]
    ok_items.sort(key=lambda x: x["속도(초)"])

    ok_models_ordered = [r["모델명"] for r in ok_items]
    failed_models = [r["모델명"] for r in err_items]

    display_rows = []
    for idx_ok, r in enumerate(ok_items):
        display_rows.append({
            "선택": "⭐ 사용중" if idx_ok == 0 else f"{idx_ok + 1}순위",
            "모델명": r["모델명"],
            "상태": r["상태"],
            "속도(초)": r["속도(초)"]
        })
    for r in err_items:
        display_rows.append({
            "선택": "-",
            "모델명": r["모델명"],
            "상태": r["상태"],
            "속도(초)": None
        })

    fastest = ok_items[0] if ok_items else None
    return display_rows, ok_models_ordered, failed_models, fastest


def _call_gemini_vision_json_once(image_bytes, mime_type, api_key, model_name, prompt_text, use_json_mime=True):
    """공용 Gemini 이미지→JSON 단건 호출"""
    b64_img = base64.b64encode(image_bytes).decode("utf-8")
    gen_cfg = {"temperature": 0.1}
    if use_json_mime:
        gen_cfg["responseMimeType"] = "application/json"

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt_text},
                    {
                        "inline_data": {
                            "mime_type": mime_type or "image/png",
                            "data": b64_img
                        }
                    }
                ]
            }
        ],
        "generationConfig": gen_cfg
    }

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name.strip()}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key.strip()
        },
        method="POST"
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=20) as resp:
        res_json = json.loads(resp.read().decode("utf-8"))
    elapsed = time.perf_counter() - t0

    candidates = res_json.get("candidates", [])
    if not candidates:
        raise ValueError("응답 후보 없음")

    raw_text = "".join(
        p.get("text", "")
        for p in candidates[0].get("content", {}).get("parts", [])
    ).strip()
    raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
    raw_text = re.sub(r"\s*```$", "", raw_text)

    parsed = json.loads(raw_text)
    return parsed, elapsed


def run_gemini_vision_auto(image_bytes, mime_type, api_key, prompt_text, candidate_models, max_attempts=10):
    """후보 모델 순서대로 시도하고 오류(404/429/500/503/지연 등) 시 자동 전환"""
    models_to_try = list(dict.fromkeys([m.strip() for m in candidate_models if str(m).strip()]))[:max_attempts]
    if not models_to_try:
        raise RuntimeError("시도할 Gemini 모델 목록이 비어 있습니다. API 키와 모델 설정을 확인해 주세요.")

    tried_logs = []
    failed_names = []
    for m_name in models_to_try:
        try:
            parsed, elapsed = _call_gemini_vision_json_once(image_bytes, mime_type, api_key, m_name, prompt_text, use_json_mime=True)
            return parsed, m_name, elapsed, tried_logs, failed_names
        except urllib.error.HTTPError as he:
            err_body = he.read().decode("utf-8", errors="ignore")
            if he.code in (401, 403):
                raise RuntimeError(f"Gemini API 키 인증/권한 오류 ({he.code}): {err_body[:300]}")
            if he.code == 400 and ("json" in err_body.lower() or "mime" in err_body.lower()):
                try:
                    parsed, elapsed = _call_gemini_vision_json_once(image_bytes, mime_type, api_key, m_name, prompt_text, use_json_mime=False)
                    return parsed, m_name, elapsed, tried_logs, failed_names
                except urllib.error.HTTPError as he2:
                    tried_logs.append(f"{m_name}(HTTP {he2.code})")
                    failed_names.append(m_name)
                    continue
                except Exception:
                    tried_logs.append(f"{m_name}(응답파싱실패)")
                    failed_names.append(m_name)
                    continue
            tried_logs.append(f"{m_name}(HTTP {he.code})")
            failed_names.append(m_name)
            continue
        except (urllib.error.URLError, TimeoutError):
            tried_logs.append(f"{m_name}(시간초과/연결오류)")
            failed_names.append(m_name)
            continue
        except (json.JSONDecodeError, ValueError):
            tried_logs.append(f"{m_name}(형식오류)")
            failed_names.append(m_name)
            continue

    raise RuntimeError(f"모든 후보 모델 호출 실패: {', '.join(tried_logs)}")


def analyze_fotmob_screenshot_auto(image_bytes, mime_type, api_key, candidate_models, max_attempts=10):
    """풋몹 '부상 및 출장 정지 선수' 캡처 분석"""
    prompt = """이 이미지는 축구 사이트(FotMob 등)의 '부상 및 출장 정지 선수' 캡처입니다.
레이아웃은 왼쪽 열이 홈팀(home), 오른쪽 열이 원정팀(away)입니다.
이미지의 모든 선수를 빠짐없이 추출해서 마크다운 코드블록 없이 순수 JSON으로만 응답하세요.

규칙:
1. en_name: 이미지에 적힌 선수 영문 이름 그대로 (악센트·특수문자 유지).
2. reason: 아이콘과 문구를 기준으로 반드시 아래 4가지 중 하나로만 분류:
   - 빨간 십자가(+) 아이콘 또는 부상 문구(근육/햄스트링/발목/무릎/타박상/부상 등) -> "부상"
   - 물음표(?) 아이콘 또는 의심/출전 불투명 문구 -> "결장의심"
   - 레드카드/옐로카드/출장 정지/징계 문구 -> "징계/퇴장"
   - 그 외 사유(개인 사유, 대표팀 차출 등) -> "기타"
3. note: 선수 이름 아래 적힌 상세 사유 및 복귀 예정 시기 전체 (예: "근육 부상 / 1월 2027 초반"). 없으면 "-".
4. 한쪽 열이 비어 있으면 빈 배열 []로 반환.

응답 JSON 형식:
{
  "home": [
    {"en_name": "Carlos Augusto", "reason": "부상", "note": "근육 부상 / 1월 2027 초반"}
  ],
  "away": [
    {"en_name": "Josip Šutalo", "reason": "부상", "note": "햄스트링 부상 / 1월 2027 초반"}
  ]
}"""
    parsed, used_model, elapsed, tried_logs, failed_names = run_gemini_vision_auto(
        image_bytes, mime_type, api_key, prompt, candidate_models, max_attempts=max_attempts
    )
    clean_parsed = {
        "home": parsed.get("home", []) if isinstance(parsed, dict) and isinstance(parsed.get("home"), list) else [],
        "away": parsed.get("away", []) if isinstance(parsed, dict) and isinstance(parsed.get("away"), list) else []
    }
    return clean_parsed, used_model, elapsed, tried_logs, failed_names


def analyze_schedule_screenshot_auto(image_bytes, mime_type, api_key, known_teams, candidate_models, max_attempts=10):
    """축구 경기 일정(매치업) 캡처에서 홈 vs 원정 경기 목록 추출 및 등록 팀명 자동 매핑"""
    known_str = ", ".join(known_teams[:250])
    prompt = f"""이 이미지는 축구 경기 일정(FotMob, 네이버 스포츠, 프로토/베트맨, 플래시스코어 등) 캡처입니다.
이미지에 표시된 모든 축구 경기를 위에서 아래 순서대로 빠짐없이 추출해서 마크다운 코드블록 없이 순수 JSON으로만 응답하세요.

[앱에 등록된 공식 팀명 목록]
{known_str}

규칙:
1. 각 경기의 홈팀(보통 왼쪽 또는 위쪽)과 원정팀(보통 오른쪽 또는 아래쪽)을 정확히 구분하세요.
2. home, away: 위 [앱에 등록된 공식 팀명 목록]에 해당하는 팀이 있으면 영문/약칭/오타를 반드시 그 목록에 있는 정확한 표기로 통일해 적으세요. (예: Nottm Forest/노팅엄 -> 노팅엄포레스트, Man City -> 맨체스터시티)
3. 목록에 없는 새 팀이면 한국어 정식 팀명(띄어쓰기 최소화)으로 적으세요.
4. raw_home, raw_away: 이미지에 적혀 있는 원본 팀명 그대로 적으세요.
5. 날짜 헤더, 리그명, 배당률, 경기 시간, 방송사 정보 등은 제외하고 실제 경기 대진만 추출하세요.

응답 JSON 형식:
{{
  "matches": [
    {{"home": "노팅엄포레스트", "away": "뉴캐슬", "raw_home": "노팅엄", "raw_away": "뉴캐슬"}}
  ]
}}"""
    parsed, used_model, elapsed, tried_logs, failed_names = run_gemini_vision_auto(
        image_bytes, mime_type, api_key, prompt, candidate_models, max_attempts=max_attempts
    )
    raw_matches = parsed.get("matches", []) if isinstance(parsed, dict) and isinstance(parsed.get("matches"), list) else []
    cleaned = []
    for m in raw_matches:
        if not isinstance(m, dict):
            continue
        h_raw = str(m.get("raw_home", m.get("home", ""))).strip()
        a_raw = str(m.get("raw_away", m.get("away", ""))).strip()
        h_name, h_ok = match_known_team(m.get("home", h_raw), known_teams)
        if not h_ok and h_raw:
            h_alt, h_alt_ok = match_known_team(h_raw, known_teams)
            if h_alt_ok:
                h_name, h_ok = h_alt, True
        a_name, a_ok = match_known_team(m.get("away", a_raw), known_teams)
        if not a_ok and a_raw:
            a_alt, a_alt_ok = match_known_team(a_raw, known_teams)
            if a_alt_ok:
                a_name, a_ok = a_alt, True
        if h_name or a_name:
            cleaned.append({
                "home": h_name,
                "away": a_name,
                "raw_home": h_raw,
                "raw_away": a_raw,
                "home_matched": h_ok,
                "away_matched": a_ok
            })
    return cleaned, used_model, elapsed, tried_logs, failed_names


team_col_name = get_col_name(df_injuries, ["팀명"], 2)
league_col_name = get_col_name(df_injuries, ["리그명"], 1)
en_col_name = get_col_name(df_injuries, ["선수영문명", "영문명"], 3)
kr_col_name = get_col_name(df_injuries, ["선수한글명", "한글명"], 4)

all_known_teams = set()
if not df_injuries.empty and team_col_name:
    all_known_teams.update(df_injuries[team_col_name].dropna().unique())
if not df_stats_red.empty:
    for col_cand in ["홈팀", "Home"]:
        if col_cand in df_stats_red.columns:
            all_known_teams.update(df_stats_red[col_cand].dropna().unique())
            break
    for col_cand in ["원정팀", "Away"]:
        if col_cand in df_stats_red.columns:
            all_known_teams.update(df_stats_red[col_cand].dropna().unique())
            break
if logo_map:
    all_known_teams.update(logo_map.keys())
all_known_teams.update(["웨스트햄", "리버풀", "맨체스터시티", "아스날", "첼시", "토트넘", "맨체스터유나이티드", "뉴캐슬", "아스톤빌라", "브라이튼"])
all_team_options = sorted([str(t).strip() for t in all_known_teams if str(t).strip() and str(t).strip() != "nan"])

matched_teams = [t for t in all_team_options if find_team_logo_id(t, logo_map)]
unmatched_teams = [t for t in all_team_options if not find_team_logo_id(t, logo_map)]

with st.expander(f"🛡️ 구단 로고 파일 적용 현황 확인 (드라이브 총 {len(logo_map)}개 / 매칭 {len(matched_teams)}개, 미등록 {len(unmatched_teams)}개)", expanded=False):
    st.caption("새 팀이 생기면 구글 드라이브 로고 폴더에 `한글팀명.png` (또는 `.jpg`) 파일을 넣은 뒤 왼쪽 사이드바의 [🔄 새 로고 파일 새로고침]을 누르세요.")
    l_col1, l_col2 = st.columns(2)
    with l_col1:
        st.markdown(f"**✅ 로고 적용 완료 팀 ({len(matched_teams)}개)**")
        st.write(", ".join(matched_teams) if matched_teams else "없음")
    with l_col2:
        st.markdown(f"**⚠️ 로고 미등록 팀 ({len(unmatched_teams)}개)**")
        st.write(", ".join(unmatched_teams) if unmatched_teams else "모든 팀에 로고가 적용되어 있습니다! 🎉")

# 세션 상태 초기화 (마지막 입력 시즌, 라운드, 자동변환 설정, 스캔 메모장, 일정 스캔, Gemini 설정)
if "saved_season_val" not in st.session_state:
    init_season = "25-26"
    if not df_injuries.empty and "시즌" in df_injuries.columns:
        valid_seasons = [str(x).strip() for x in df_injuries["시즌"].dropna().tolist() if str(x).strip() and str(x).strip() != "nan"]
        if valid_seasons:
            init_season = valid_seasons[-1]
    st.session_state.saved_season_val = init_season

if "league_rounds_map" not in st.session_state:
    st.session_state.league_rounds_map = {}

if "saved_auto_kr_opt" not in st.session_state:
    st.session_state.saved_auto_kr_opt = True

if "gemini_api_key_mem" not in st.session_state:
    st.session_state.gemini_api_key_mem = get_default_gemini_key()

if "gemini_auto_mode" not in st.session_state:
    st.session_state.gemini_auto_mode = True

if "gemini_model_mem" not in st.session_state:
    st.session_state.gemini_model_mem = ""

if "gemini_last_ok_model" not in st.session_state:
    st.session_state.gemini_last_ok_model = ""

if "gemini_last_ok_sec" not in st.session_state:
    st.session_state.gemini_last_ok_sec = None

if "gemini_ok_models_order" not in st.session_state:
    st.session_state.gemini_ok_models_order = []

if "gemini_failed_models" not in st.session_state:
    st.session_state.gemini_failed_models = []

if "gemini_speed_results" not in st.session_state:
    st.session_state.gemini_speed_results = []

if "scan_memo_missing" not in st.session_state:
    st.session_state.scan_memo_missing = []

if "scan_memo_returned" not in st.session_state:
    st.session_state.scan_memo_returned = []

if "scan_memo_matched" not in st.session_state:
    st.session_state.scan_memo_matched = []

if "active_scan_item_id" not in st.session_state:
    st.session_state.active_scan_item_id = None

if "scanned_schedule_draft" not in st.session_state:
    st.session_state.scanned_schedule_draft = []

if "schedule_scan_nonce" not in st.session_state:
    st.session_state.schedule_scan_nonce = 0

if "schedule_scan_meta" not in st.session_state:
    st.session_state.schedule_scan_meta = ""

# 1단계: 리그 먼저 선택 + 진행 라운드 입력
base_competitions = [
    "PL", "EFL", "챔피언십", "Eredivisie", "에레디비지에",
    "UCL", "UEL", "UECL",
    "LaLiga", "SerieA", "Bundesliga", "Ligue1", "컵대회"
]

sheet_all_competitions = []
if not df_injuries.empty and league_col_name:
    sheet_all_competitions += [str(x).strip() for x in df_injuries[league_col_name].dropna().unique() if str(x).strip() and str(x).strip() != "nan"]
if not df_stats_red.empty and lg_col_name in df_stats_red.columns:
    sheet_all_competitions += [str(x).strip() for x in df_stats_red[lg_col_name].dropna().unique() if str(x).strip() and str(x).strip() != "nan"]

comp_options = []
for c in sheet_all_competitions + base_competitions:
    if c not in comp_options:
        comp_options.append(c)
comp_options.append("전체 보기 (통합)")
comp_options.append("➕ 직접 입력 (새 대회/리그)")

c_lg1, c_lg2, c_lg3, c_lg4 = st.columns([1.1, 1.3, 0.8, 0.9])
selected_comp_raw = c_lg1.selectbox("1️⃣ 작업할 리그/대회 먼저 선택", comp_options, index=0)

if selected_comp_raw == "➕ 직접 입력 (새 대회/리그)":
    custom_comp_input = c_lg1.text_input("새 대회/리그명 입력", placeholder="예: K리그1, 포르투갈리그 등", key="custom_comp_top")
    selected_comp = custom_comp_input.strip() if custom_comp_input.strip() else "기타리그"
else:
    selected_comp = selected_comp_raw

auto_title_map = {
    "PL": "잉글랜드 1부리그(PL) 기록",
    "EPL": "잉글랜드 1부리그(PL) 기록",
    "EFL": "잉글랜드 챔피언십(2부) 기록",
    "챔피언십": "잉글랜드 챔피언십(2부) 기록",
    "CHAMPIONSHIP": "잉글랜드 챔피언십(2부) 기록",
    "EREDIVISIE": "네덜란드 에레디비지에 기록",
    "에레디비지에": "네덜란드 에레디비지에 기록",
    "ED": "네덜란드 에레디비지에 기록",
    "UCL": "UEFA 챔피언스리그 기록",
    "챔스": "UEFA 챔피언스리그 기록",
    "UEL": "UEFA 유로파리그 기록",
    "유로파": "UEFA 유로파리그 기록",
    "UECL": "UEFA 컨퍼런스리그 기록",
    "LALIGA": "스페인 라리가 기록",
    "라리가": "스페인 라리가 기록",
    "SERIEA": "이탈리아 세리에A 기록",
    "세리에A": "이탈리아 세리에A 기록",
    "BUNDESLIGA": "독일 분데스리가 기록",
    "분데스리가": "독일 분데스리가 기록",
    "LIGUE1": "프랑스 리그1 기록",
    "리그1": "프랑스 리그1 기록",
    "컵대회": "자국 컵대회 기록",
    "전체 보기 (통합)": "시즌 통합 기록"
}
default_title_val = auto_title_map.get(selected_comp.upper(), auto_title_map.get(selected_comp, f"{selected_comp} 기록"))
inj_league_title = c_lg2.text_input("2️⃣ 카드 리포트 기준 표기", value=default_title_val)

# 리그별 직전 라운드(진행 경기 수) 입력 및 기억
default_round = st.session_state.league_rounds_map.get(selected_comp, 10)
current_round = c_lg3.number_input(
    f"3️⃣ [{selected_comp}] 진행 라운드",
    min_value=1,
    max_value=60,
    value=int(default_round),
    step=1,
    key=f"round_input_{selected_comp}",
    help="직전 라운드까지 진행된 경기 수를 입력하면 선수 등급(핵심주전/주전/로테이션/백업)을 자동 계산합니다."
)
st.session_state.league_rounds_map[selected_comp] = current_round

c_lg4.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
show_all_teams_toggle = c_lg4.checkbox("🌐 전체 팀 표시", value=False)

league_teams_set = set()
if selected_comp != "전체 보기 (통합)":
    if not df_injuries.empty and team_col_name and league_col_name:
        lg_inj = df_injuries[df_injuries[league_col_name].astype(str).str.strip().str.upper() == selected_comp.upper()]
        league_teams_set.update(lg_inj[team_col_name].dropna().astype(str).str.strip().tolist())
    if not df_stats_red.empty and lg_col_name in df_stats_red.columns:
        lg_st = df_stats_red[df_stats_red[lg_col_name].astype(str).str.strip().str.upper() == selected_comp.upper()]
        for col_cand in ["홈팀", "Home", "원정팀", "Away"]:
            if col_cand in lg_st.columns:
                league_teams_set.update(lg_st[col_cand].dropna().astype(str).str.strip().tolist())

league_teams_set = {t for t in league_teams_set if t and t != "nan"}
team_options = all_team_options if (show_all_teams_toggle or not league_teams_set or selected_comp == "전체 보기 (통합)") else sorted(league_teams_set)

# 2단계: 작업 바구니 (매치업 묶음 vs 여러 팀 다중 선택)
st.markdown("#### 🧺 오늘 작성할 경기 / 팀 작업 바구니")
work_mode = st.radio(
    "출력 및 작업 방식 선택",
    ["🤝 매치업(홈 vs 원정) 묶음 모드", "🧺 여러 팀 다중 선택 모드"],
    horizontal=True,
    label_visibility="collapsed"
)

if "matchup_queue" not in st.session_state:
    st.session_state.matchup_queue = []

active_teams = []
matchup_list = []

if work_mode == "🤝 매치업(홈 vs 원정) 묶음 모드":
    # 기존 수동 입력 기능 유지
    m_c1, m_c2, m_c3, m_c4 = st.columns([1.4, 1.4, 0.8, 0.7])
    pick_home = m_c1.selectbox("🏠 홈팀 선택", team_options, index=0, key="pick_match_home")
    default_away_idx = 1 if len(team_options) > 1 else 0
    pick_away = m_c2.selectbox("✈️ 원정팀 선택", team_options, index=default_away_idx, key="pick_match_away")

    m_c3.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if m_c3.button("➕ 매치업 추가", type="primary", use_container_width=True):
        if pick_home == pick_away:
            st.warning("홈팀과 원정팀이 같습니다.")
        elif (pick_home, pick_away) in st.session_state.matchup_queue:
            st.info("이미 추가된 매치업입니다.")
        else:
            st.session_state.matchup_queue.append((pick_home, pick_away))
            st.rerun()

    m_c4.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if m_c4.button("🗑️ 전체 비우기", use_container_width=True):
        st.session_state.matchup_queue = []
        st.rerun()

    # 신규: 경기 일정 사진으로 한 번에 추가 (자동 스캔 & 검수/오타 수정)
    sched_draft_cnt = len(st.session_state.scanned_schedule_draft)
    sched_exp_title = (
        f"📸 경기 일정 사진으로 한 번에 추가 (검수 대기 {sched_draft_cnt}경기)"
        if sched_draft_cnt > 0
        else "📸 경기 일정 사진으로 한 번에 추가 (자동 스캔 · 오타 수정)"
    )
    with st.expander(sched_exp_title, expanded=(sched_draft_cnt > 0)):
        st.caption("풋몹 · 네이버 스포츠 · 프로토 등의 경기 일정 캡처를 올리면 등록된 팀명으로 자동 매칭합니다. 검수 후 오타를 수정해 바구니에 한 번에 담을 수 있습니다.")
        su_c1, su_c2 = st.columns([2.2, 1.0])
        sched_img = su_c1.file_uploader(
            "경기 일정 캡처 업로드 (PNG / JPG / WEBP)",
            type=["png", "jpg", "jpeg", "webp"],
            key="schedule_scan_uploader",
            label_visibility="collapsed"
        )
        if su_c2.button("🔍 경기 일정 스캔하기", type="primary", key="btn_scan_schedule", use_container_width=True):
            if not st.session_state.gemini_api_key_mem:
                st.warning("Gemini API 키가 없습니다. 좌측 [📸 사진스캔] 탭 설정 또는 Secrets에 GEMINI_API_KEY를 등록해 주세요.")
            elif sched_img is None:
                st.warning("먼저 경기 일정 캡처 이미지를 올려주세요.")
            else:
                with st.spinner("경기 일정 이미지에서 대진을 추출하고 팀명을 매칭 중..."):
                    try:
                        # 현재 선택 리그 팀을 앞에 두고 전체 등록 팀 목록 전달
                        prioritized_teams = list(team_options) + [t for t in all_team_options if t not in team_options]
                        ordered_cands = build_ordered_gemini_candidates(st.session_state.gemini_api_key_mem)
                        matches_found, used_m, elap_s, tried_l, new_f = analyze_schedule_screenshot_auto(
                            sched_img.getvalue(),
                            sched_img.type or "image/png",
                            st.session_state.gemini_api_key_mem,
                            prioritized_teams,
                            ordered_cands,
                            max_attempts=10 if st.session_state.gemini_auto_mode else 1
                        )
                        st.session_state.gemini_last_ok_model = used_m
                        st.session_state.gemini_last_ok_sec = round(elap_s, 2)
                        if new_f:
                            cur_f = list(st.session_state.get("gemini_failed_models", []))
                            for nf in new_f:
                                if nf not in cur_f:
                                    cur_f.append(nf)
                            st.session_state.gemini_failed_models = cur_f

                        st.session_state.schedule_scan_nonce += 1
                        nonce = st.session_state.schedule_scan_nonce
                        draft_items = []
                        for idx_s, m_item in enumerate(matches_found):
                            m_item["uid"] = f"sch_{nonce}_{idx_s}"
                            draft_items.append(m_item)
                        st.session_state.scanned_schedule_draft = draft_items
                        st.session_state.schedule_scan_meta = f"{len(draft_items)}경기 추출 완료 · 사용 모델: `{used_m}` ({elap_s:.2f}초)"
                        if not draft_items:
                            st.warning("이미지에서 경기 일정을 찾지 못했습니다. 경기 목록이 선명하게 보이도록 다시 캡처해 보세요.")
                        else:
                            st.rerun()
                    except Exception as se:
                        st.error(f"경기 일정 스캔 실패: {se}")

        if sched_img is not None and not st.session_state.scanned_schedule_draft:
            st.image(sched_img, width=420)

        if st.session_state.scanned_schedule_draft:
            if st.session_state.schedule_scan_meta:
                st.caption(f"ℹ️ {st.session_state.schedule_scan_meta}")

            prioritized_dropdown = list(team_options) + [t for t in all_team_options if t not in team_options] + ["✏️ 직접 입력"]
            resolved_rows = []
            swap_target_uid = None
            delete_target_uid = None

            hdr_cols = st.columns([0.4, 1.5, 0.35, 1.5, 1.15, 0.35])
            hdr_cols[0].caption("상태")
            hdr_cols[1].caption("🏠 홈팀 (수정 가능)")
            hdr_cols[2].caption("교체")
            hdr_cols[3].caption("✈️ 원정팀 (수정 가능)")
            hdr_cols[4].caption("캡처 원본")
            hdr_cols[5].caption("삭제")

            for row_idx, item in enumerate(st.session_state.scanned_schedule_draft):
                uid = item["uid"]
                r_c0, r_c1, r_c2, r_c3, r_c4, r_c5 = st.columns([0.4, 1.5, 0.35, 1.5, 1.15, 0.35])

                h_def_idx = prioritized_dropdown.index(item["home"]) if item["home"] in prioritized_dropdown else prioritized_dropdown.index("✏️ 직접 입력")
                a_def_idx = prioritized_dropdown.index(item["away"]) if item["away"] in prioritized_dropdown else prioritized_dropdown.index("✏️ 직접 입력")

                with r_c1:
                    h_sel = st.selectbox(
                        f"홈팀 {row_idx + 1}",
                        prioritized_dropdown,
                        index=h_def_idx,
                        key=f"sch_hsel_{uid}",
                        label_visibility="collapsed"
                    )
                    if h_sel == "✏️ 직접 입력":
                        h_custom = st.text_input(
                            f"홈팀 직접입력 {row_idx + 1}",
                            value=item["home"],
                            key=f"sch_htxt_{uid}",
                            placeholder="홈팀명 오타 수정/입력",
                            label_visibility="collapsed"
                        )
                        final_h = clean_team_name(h_custom)
                    else:
                        final_h = h_sel

                with r_c3:
                    a_sel = st.selectbox(
                        f"원정팀 {row_idx + 1}",
                        prioritized_dropdown,
                        index=a_def_idx,
                        key=f"sch_asel_{uid}",
                        label_visibility="collapsed"
                    )
                    if a_sel == "✏️ 직접 입력":
                        a_custom = st.text_input(
                            f"원정팀 직접입력 {row_idx + 1}",
                            value=item["away"],
                            key=f"sch_atxt_{uid}",
                            placeholder="원정팀명 오타 수정/입력",
                            label_visibility="collapsed"
                        )
                        final_a = clean_team_name(a_custom)
                    else:
                        final_a = a_sel

                both_ok = bool(final_h and final_a and final_h != final_a and final_h in all_team_options and final_a in all_team_options)
                r_c0.markdown(
                    "<div style='padding-top:6px; font-size:15px;'>" + ("✅" if both_ok else "⚠️") + "</div>",
                    unsafe_allow_html=True
                )

                if r_c2.button("⇄", key=f"sch_swap_{uid}", help="홈/원정 맞바꾸기", use_container_width=True):
                    swap_target_uid = (uid, final_h, final_a)

                raw_disp = f"{item.get('raw_home', '')} vs {item.get('raw_away', '')}"
                r_c4.markdown(
                    f"<div style='font-size:11px; color:#94a3b8; padding-top:8px; line-height:1.3;'>{raw_disp}</div>",
                    unsafe_allow_html=True
                )

                if r_c5.button("✖", key=f"sch_del_{uid}", help="이 경기 제외", use_container_width=True):
                    delete_target_uid = uid

                resolved_rows.append((uid, final_h, final_a))

            if swap_target_uid is not None:
                t_uid, cur_h, cur_a = swap_target_uid
                for it in st.session_state.scanned_schedule_draft:
                    if it["uid"] == t_uid:
                        it["home"], it["away"] = cur_a, cur_h
                        it["raw_home"], it["raw_away"] = it.get("raw_away", ""), it.get("raw_home", "")
                        break
                for pk in [f"sch_hsel_{t_uid}", f"sch_asel_{t_uid}", f"sch_htxt_{t_uid}", f"sch_atxt_{t_uid}"]:
                    st.session_state.pop(pk, None)
                st.rerun()

            if delete_target_uid is not None:
                st.session_state.scanned_schedule_draft = [
                    it for it in st.session_state.scanned_schedule_draft if it["uid"] != delete_target_uid
                ]
                for pk in [f"sch_hsel_{delete_target_uid}", f"sch_asel_{delete_target_uid}", f"sch_htxt_{delete_target_uid}", f"sch_atxt_{delete_target_uid}"]:
                    st.session_state.pop(pk, None)
                st.rerun()

            st.caption("⚠️ 표시는 시트에 없는 신규 팀명이거나 홈/원정이 같은 경우입니다. 직접 수정하거나 드롭다운에서 골라주세요.")

            act_c1, act_c2, act_c3 = st.columns([1.2, 1.5, 0.8])
            replace_existing_q = act_c1.checkbox("기존 바구니 비우고 새로 담기", value=False, key="sch_replace_q_chk")
            if act_c2.button(f"✅ 바구니에 {len(resolved_rows)}경기 한 번에 담기", type="primary", key="btn_apply_sched_draft", use_container_width=True):
                if replace_existing_q:
                    st.session_state.matchup_queue = []
                added_cnt = 0
                skipped_invalid = 0
                for _, fh, fa in resolved_rows:
                    if not fh or not fa or fh == fa:
                        skipped_invalid += 1
                        continue
                    if (fh, fa) not in st.session_state.matchup_queue:
                        st.session_state.matchup_queue.append((fh, fa))
                        added_cnt += 1
                st.session_state.scanned_schedule_draft = []
                st.session_state.schedule_scan_meta = ""
                if skipped_invalid > 0:
                    st.warning(f"{added_cnt}경기 추가 완료 (팀명 미입력 또는 동일 팀 {skipped_invalid}경기 제외)")
                else:
                    st.success(f"🎉 {added_cnt}경기가 작업 바구니에 추가되었습니다!")
                st.rerun()

            if act_c3.button("🗑️ 검수 비우기", key="btn_clear_sched_draft", use_container_width=True):
                st.session_state.scanned_schedule_draft = []
                st.session_state.schedule_scan_meta = ""
                st.rerun()

    if st.session_state.matchup_queue:
        q_cols = st.columns(min(4, max(1, len(st.session_state.matchup_queue))))
        for idx_m, (mh, ma) in enumerate(st.session_state.matchup_queue):
            with q_cols[idx_m % len(q_cols)]:
                if st.button(f"❌ {mh} vs {ma}", key=f"del_match_{idx_m}", use_container_width=True):
                    st.session_state.matchup_queue.pop(idx_m)
                    st.rerun()
        matchup_list = list(st.session_state.matchup_queue)
    else:
        matchup_list = [(pick_home, pick_away)] if pick_home != pick_away else [(pick_home,)]

    for pair in matchup_list:
        for t in pair:
            if t not in active_teams:
                active_teams.append(t)
else:
    default_multi = team_options[:2] if len(team_options) >= 2 else team_options
    selected_multi_teams = st.multiselect(
        f"오늘 작업할 [{selected_comp}] 팀들을 한 번에 모두 선택하세요",
        options=team_options,
        default=default_multi,
        key=f"multi_teams_{selected_comp}"
    )
    active_teams = selected_multi_teams if selected_multi_teams else [team_options[0]]

ROLE_OPTIONS = ["주전", "핵심 주전", "로테이션", "백업", "유망주", "기타"]
REASON_OPTIONS = ["부상", "결장의심", "징계/퇴장", "기타"]


@st.cache_data(ttl=86400, show_spinner=False)
def translate_player_name_en_to_kr(en_name):
    """1순위: 위키백과 공식 한국어 선수명 / 2순위: 구글 번역기 자동 보완"""
    name = str(en_name).strip()
    if not name:
        return ""

    headers = {"User-Agent": "Mozilla/5.0 (compatible; FootballInjuryApp/1.0)"}

    for q_text in [f"{name} footballer", name]:
        try:
            params = urllib.parse.urlencode({
                "action": "query",
                "generator": "search",
                "gsrsearch": q_text,
                "gsrlimit": 3,
                "prop": "langlinks",
                "lllang": "ko",
                "format": "json"
            })
            req = urllib.request.Request(f"https://en.wikipedia.org/w/api.php?{params}", headers=headers)
            with urllib.request.urlopen(req, timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                pages = data.get("query", {}).get("pages", {})
                sorted_pages = sorted(pages.values(), key=lambda x: x.get("index", 99))
                for p in sorted_pages:
                    ll = p.get("langlinks", [])
                    if ll and ll[0].get("*"):
                        ko_title = ll[0]["*"]
                        ko_clean = re.sub(r"\s*\([^)]*\)$", "", ko_title).strip()
                        if ko_clean:
                            return ko_clean
        except Exception:
            pass

    try:
        g_params = urllib.parse.urlencode({
            "client": "gtx",
            "sl": "en",
            "tl": "ko",
            "dt": "t",
            "q": name
        })
        req = urllib.request.Request(f"https://translate.googleapis.com/translate_a/single?{g_params}", headers=headers)
        with urllib.request.urlopen(req, timeout=3) as resp:
            g_data = json.loads(resp.read().decode("utf-8"))
            if g_data and g_data[0]:
                translated = "".join([seg[0] for seg in g_data[0] if seg and seg[0]]).strip()
                if translated:
                    return translated
    except Exception:
        pass

    return ""


def compare_scan_with_sheet(scan_side_players, team_name, side_label, comp_name):
    """스캔된 선수 목록과 구글 시트 기존 명단을 대조해 신규/복귀의심/일치로 분류"""
    existing = []
    if not df_injuries.empty and team_col_name:
        sub_df = df_injuries[df_injuries[team_col_name].astype(str).str.strip() == str(team_name).strip()]
        if comp_name != "전체 보기 (통합)" and league_col_name:
            sub_df = sub_df[sub_df[league_col_name].astype(str).str.strip() == str(comp_name).strip()]

        for idx, row in sub_df.iterrows():
            raw_en = str(row.get(en_col_name, "") if en_col_name else "").strip()
            raw_kr = str(row.get(kr_col_name, "") if kr_col_name else "").strip()
            existing.append({
                "idx": idx,
                "en": raw_en,
                "en_norm": normalize_en_name(raw_en),
                "kr": raw_kr
            })

    missing, matched = [], []
    matched_indices = set()
    seen_norms = set()

    for p in scan_side_players:
        s_en = str(p.get("en_name", "")).strip()
        s_norm = normalize_en_name(s_en)
        if not s_en or not s_norm or s_norm in seen_norms:
            continue
        seen_norms.add(s_norm)

        s_reason = str(p.get("reason", "부상")).strip()
        if s_reason not in REASON_OPTIONS:
            s_reason = "부상"
        s_note = str(p.get("note", "-")).strip() or "-"

        found_ex = None
        for ex in existing:
            if ex["en_norm"] and ex["en_norm"] == s_norm:
                found_ex = ex
                break

        if found_ex is not None:
            matched_indices.add(found_ex["idx"])
            matched.append({
                "team": team_name,
                "side": side_label,
                "en_name": s_en,
                "kr_name": found_ex["kr"]
            })
        else:
            missing.append({
                "id": f"{team_name}__{s_norm}",
                "team": team_name,
                "side": side_label,
                "en_name": s_en,
                "reason": s_reason,
                "note": s_note
            })

    returned_suspect = []
    for ex in existing:
        if ex["idx"] not in matched_indices:
            returned_suspect.append({
                "idx": ex["idx"],
                "team": team_name,
                "side": side_label,
                "en_name": ex["en"],
                "kr_name": ex["kr"]
            })

    return missing, returned_suspect, matched


def _load_scanned_player_to_add(item):
    """스캔 메모장의 선수를 '추가' 탭 입력칸으로 원클릭 복사"""
    st.session_state["crud_target_team"] = item["team"]
    st.session_state["crud_active_mode"] = "➕ 추가"
    st.session_state["p_name_en"] = item["en_name"]
    st.session_state["p_reason"] = item["reason"] if item["reason"] in REASON_OPTIONS else "부상"
    st.session_state["p_note"] = item["note"] if item.get("note") else "-"
    st.session_state["p_start"] = 0
    st.session_state["p_sub"] = 0
    st.session_state["p_goals"] = 0
    st.session_state["p_assists"] = 0
    st.session_state["active_scan_item_id"] = item["id"]

    if st.session_state.get("saved_auto_kr_opt", True):
        kr_res = translate_player_name_en_to_kr(item["en_name"])
        st.session_state["p_name_kr"] = kr_res
    else:
        st.session_state["p_name_kr"] = ""


def _dismiss_memo_item(item_id):
    st.session_state.scan_memo_missing = [
        m for m in st.session_state.scan_memo_missing if m["id"] != item_id
    ]
    if st.session_state.get("active_scan_item_id") == item_id:
        st.session_state.active_scan_item_id = None


def _clear_scan_memo():
    st.session_state.scan_memo_missing = []
    st.session_state.scan_memo_returned = []
    st.session_state.scan_memo_matched = []
    st.session_state.active_scan_item_id = None


def _load_returned_player_to_rm(team_name, sheet_idx):
    st.session_state["crud_target_team"] = team_name
    st.session_state["crud_active_mode"] = "🗑️ 복귀"
    st.session_state.pop("sel_remove_player", None)
    st.session_state["pending_rm_idx"] = sheet_idx


def render_scan_memo_bar(key_prefix="bar"):
    """신규 대기 선수를 어디서든 클릭 한 번으로 불러오는 메모장"""
    memo_list = st.session_state.get("scan_memo_missing", [])
    if not memo_list:
        return

    with st.container(border=True):
        h1, h2 = st.columns([2.2, 0.9])
        h1.markdown(f"**📌 스캔 대기 메모장 ({len(memo_list)}명 남음)**")
        h2.button("전체 비우기", key=f"{key_prefix}_clear_memo", on_click=_clear_scan_memo, use_container_width=True)

        for i, item in enumerate(memo_list):
            c_txt, c_load, c_del = st.columns([2.1, 1.0, 0.45])
            c_txt.markdown(
                f"<div style='font-size:12px; line-height:1.35; padding-top:4px;'>"
                f"<b>[{item['team']}]</b> {item['en_name']}<br>"
                f"<span style='color:#94a3b8;'>{item['reason']} · {item['note']}</span></div>",
                unsafe_allow_html=True
            )
            c_load.button(
                "📝 불러오기",
                key=f"{key_prefix}_load_{i}_{item['id']}",
                on_click=_load_scanned_player_to_add,
                args=(item,),
                use_container_width=True
            )
            c_del.button(
                "✖",
                key=f"{key_prefix}_del_{i}_{item['id']}",
                on_click=_dismiss_memo_item,
                args=(item["id"],),
                use_container_width=True
            )


def calculate_player_role(start_cnt, sub_cnt, total_rounds, is_u21=False):
    """진행 라운드 대비 선발/출전 비율로 선수 등급 자동 계산"""
    r = max(1, int(total_rounds))
    start_pct = (start_cnt / r) * 100.0
    app_pct = ((start_cnt + sub_cnt) / r) * 100.0

    if start_pct >= 80.0:
        rec = "핵심 주전"
    elif start_pct >= 50.0:
        rec = "주전"
    elif app_pct >= 50.0:
        rec = "로테이션"
    else:
        rec = "유망주" if is_u21 else "백업"
    return rec, start_pct, app_pct


def render_role_criteria_box():
    """선수 등급 산정 기준표 (상시 참고용)"""
    st.markdown(
        f"""
        <div style="background:#0f172a; border:1px solid #334155; border-radius:8px; padding:10px 12px; font-size:12px; color:#cbd5e1; margin-top:8px; line-height:1.6;">
            <div style="font-weight:800; color:#38bdf8; margin-bottom:4px;">📏 선수 등급 산정 기준 (현재 기준: {current_round}라운드)</div>
            • <b style="color:#a78bfa;">핵심 주전</b>: 선발 비율 <b>80% 이상</b><br>
            • <b style="color:#f87171;">주전</b>: 선발 비율 <b>50% 이상</b> (80% 미만)<br>
            • <b style="color:#60a5fa;">로테이션</b>: (선발+교체) 비율 <b>50% 이상</b><br>
            • <b style="color:#94a3b8;">백업</b>: (선발+교체) 비율 <b>50% 미만</b><br>
            • <b style="color:#34d399;">유망주</b>: 백업 중 <b>21세 이하</b>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_crud_panel(target_team):
    """좌측 고정 선수 관리 패널 (리런되어도 절대 접히지 않음)"""
    team_competitions = []
    if not df_injuries.empty and team_col_name and league_col_name:
        team_rows_crud = df_injuries[df_injuries[team_col_name].astype(str).str.strip() == str(target_team).strip()]
        team_competitions = [
            str(x).strip()
            for x in team_rows_crud[league_col_name].dropna().unique()
            if str(x).strip() and str(x).strip() != "nan"
        ]

    crud_mode = st.radio(
        "작업 메뉴 선택",
        ["➕ 추가", "✏️ 수정", "🗑️ 복귀", "⚡ 복제", "🔄 등급갱신", "📸 사진스캔"],
        horizontal=True,
        key="crud_active_mode",
        label_visibility="collapsed"
    )

    if crud_mode == "➕ 추가":
        render_scan_memo_bar(key_prefix="add_top")

        st.session_state.setdefault("p_name_en", "")
        st.session_state.setdefault("p_name_kr", "")
        st.session_state.setdefault("p_start", 0)
        st.session_state.setdefault("p_sub", 0)
        st.session_state.setdefault("p_goals", 0)
        st.session_state.setdefault("p_assists", 0)
        st.session_state.setdefault("p_reason", "부상")
        st.session_state.setdefault("p_note", "-")

        f_s1, f_s2 = st.columns([0.8, 1.4])

        def _sync_season():
            val = st.session_state.get("add_inj_season_input", "").strip()
            if val:
                st.session_state.saved_season_val = val

        add_season = f_s1.text_input(
            "시즌 (유지됨)",
            value=st.session_state.saved_season_val,
            key="add_inj_season_input",
            on_change=_sync_season
        )

        add_comp_list = [c for c in comp_options if c not in ["전체 보기 (통합)", "➕ 직접 입력 (새 대회/리그)"]]
        if selected_comp not in ["전체 보기 (통합)", "➕ 직접 입력 (새 대회/리그)"] and selected_comp not in add_comp_list:
            add_comp_list.insert(0, selected_comp)
        add_comp_list.append("➕ 직접 입력")

        default_add_idx = add_comp_list.index(selected_comp) if selected_comp in add_comp_list else 0
        sel_add_league = f_s2.selectbox("대회/리그 선택", add_comp_list, index=default_add_idx, key="add_inj_league_sel")
        add_league = f_s2.text_input("새 대회명 입력", placeholder="예: 에레디비지에", key="add_inj_league_custom") if sel_add_league == "➕ 직접 입력" else sel_add_league

        add_team = st.text_input("팀명 (자동 정제됨)", value=target_team, key=f"add_inj_team_{target_team}")

        def _sync_auto_kr_opt():
            st.session_state["saved_auto_kr_opt"] = st.session_state.get("auto_kr_name_chk", True)

        tr_c1, tr_c2 = st.columns([1.5, 0.7])
        tr_c1.checkbox(
            "🔤 영문→한글 자동변환 (체크 유지)",
            value=st.session_state["saved_auto_kr_opt"],
            key="auto_kr_name_chk",
            on_change=_sync_auto_kr_opt
        )

        def _auto_fill_kr_name():
            if st.session_state.get("saved_auto_kr_opt", True):
                en_val = st.session_state.get("p_name_en", "").strip()
                if en_val:
                    kr_res = translate_player_name_en_to_kr(en_val)
                    if kr_res:
                        st.session_state["p_name_kr"] = kr_res

        def _manual_fill_kr_name():
            en_val = st.session_state.get("p_name_en", "").strip()
            if en_val:
                kr_res = translate_player_name_en_to_kr(en_val)
                if kr_res:
                    st.session_state["p_name_kr"] = kr_res

        tr_c2.button(
            "🔍 한글 변환",
            use_container_width=True,
            on_click=_manual_fill_kr_name,
            help="영문명을 바탕으로 한글명을 다시 검색합니다."
        )

        f1, f2, f3 = st.columns([1.2, 1.2, 0.8])
        p_name_en = f1.text_input("선수 영문명", placeholder="Lucas Paquetá", key="p_name_en", on_change=_auto_fill_kr_name)
        p_name_kr = f2.text_input("선수 한글명", placeholder="루카스 파케타", key="p_name_kr")
        p_pos = f3.selectbox("포지션", ["FW", "MF", "DF", "GK"], key="p_pos")

        f4, f5, f6, f7 = st.columns(4)
        p_start = f4.number_input("선발", min_value=0, key="p_start")
        p_sub = f5.number_input("교체", min_value=0, key="p_sub")
        p_goals = f6.number_input("골", min_value=0, key="p_goals")
        p_assists = f7.number_input("도움", min_value=0, key="p_assists")

        u21_c1, u21_c2 = st.columns([1.1, 1.1])
        auto_apply_role = u21_c1.checkbox("⚡ 추천 등급 자동 적용", value=True, key="add_auto_role_chk")
        is_u21_add = u21_c2.checkbox("🌱 21세 이하 (백업→유망주)", value=False, key="add_u21_chk")
        rec_role, s_pct, a_pct = calculate_player_role(p_start, p_sub, current_round, is_u21=is_u21_add)
        st.info(f"📊 **{current_round}R 기준** | 선발 **{s_pct:.1f}%** · 출전 **{a_pct:.1f}%** → 추천 등급: **`{rec_role}`**")

        f8, f9 = st.columns(2)
        if auto_apply_role:
            p_role = f8.selectbox("팀 내 역할 (자동)", ROLE_OPTIONS, index=ROLE_OPTIONS.index(rec_role), key=f"p_role_auto_{rec_role}")
        else:
            p_role = f8.selectbox("팀 내 역할 (수동)", ROLE_OPTIONS, index=0, key="p_role_manual")

        p_reason = f9.selectbox("결장 사유", REASON_OPTIONS, key="p_reason")
        p_note = st.text_input("특이사항", placeholder="예: 복귀 예정 10월", key="p_note")

        if st.button("💾 구글 시트에 저장", type="primary", use_container_width=True):
            safe_team = clean_team_name(add_team)
            season_to_save = add_season.strip() or st.session_state.saved_season_val
            st.session_state.saved_season_val = season_to_save

            if not add_league.strip():
                st.warning("대회/리그명을 입력해 주세요.")
            elif p_name_en.strip() or p_name_kr.strip():
                client = get_gspread_client()
                if client:
                    try:
                        spreadsheet = client.open_by_key(spreadsheet_id)
                        ws_inj = spreadsheet.worksheet(injury_sheet_name)
                        new_row = [
                            season_to_save, add_league.strip(), safe_team,
                            p_name_en.strip(), p_name_kr.strip(),
                            p_pos, p_start, p_sub, p_goals, p_assists,
                            p_role, p_reason, p_note.strip() if p_note.strip() else "-"
                        ]
                        ws_inj.append_row(new_row, value_input_option="USER_ENTERED")
                        time.sleep(0.3)
                        st.cache_data.clear()

                        saved_norm = normalize_en_name(p_name_en)
                        active_id = st.session_state.get("active_scan_item_id")
                        st.session_state.scan_memo_missing = [
                            m for m in st.session_state.scan_memo_missing
                            if m["id"] != active_id
                            and not (m["team"] == safe_team and normalize_en_name(m["en_name"]) == saved_norm and saved_norm != "")
                        ]
                        st.session_state.active_scan_item_id = None

                        for reset_k in ["p_name_en", "p_name_kr", "p_start", "p_sub", "p_goals", "p_assists", "p_reason", "p_note"]:
                            st.session_state.pop(reset_k, None)
                        st.success(f"🎉 [{safe_team}] {p_name_kr or p_name_en} 저장 완료!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"저장 실패: {e}")
                else:
                    st.warning("구글 시트 연결 실패.")
            else:
                st.warning("선수 이름을 입력해 주세요.")

        render_role_criteria_box()

    elif crud_mode == "✏️ 수정":
        if not df_injuries.empty and team_col_name:
            filtered_df_edit = df_injuries[df_injuries[team_col_name].astype(str).str.strip() == str(target_team).strip()]
            if selected_comp != "전체 보기 (통합)" and league_col_name:
                filtered_df_edit = filtered_df_edit[filtered_df_edit[league_col_name].astype(str).str.strip() == str(selected_comp).strip()]

            if not filtered_df_edit.empty:
                edit_player_ids = []
                edit_player_labels = {}
                for idx, row in filtered_df_edit.iterrows():
                    lg_tag = row.get(league_col_name, "") if league_col_name else ""
                    kr = row.get("선수한글명", row.get(df_injuries.columns[4], ""))
                    en = row.get("선수영문명", row.get(df_injuries.columns[3], ""))
                    edit_player_ids.append(idx)
                    edit_player_labels[idx] = f"[{lg_tag}] {kr} ({en})" if kr and en else f"[{lg_tag}] {kr or en}"

                if "edit_selected_idx" not in st.session_state or st.session_state.edit_selected_idx not in edit_player_ids:
                    st.session_state.edit_selected_idx = edit_player_ids[0]

                sel_idx = st.selectbox("수정할 선수 선택", edit_player_ids, format_func=lambda x: edit_player_labels[x], key="edit_selected_idx")
                target_row_data = filtered_df_edit.loc[sel_idx]

                e_col1, e_col2 = st.columns(2)
                curr_lg_val = str(target_row_data.get(league_col_name, "PL")).strip() if league_col_name else "PL"
                edit_comp_options = [c for c in comp_options if c not in ["전체 보기 (통합)", "➕ 직접 입력 (새 대회/리그)"]]
                if curr_lg_val not in edit_comp_options:
                    edit_comp_options.insert(0, curr_lg_val)
                edit_comp_options.append("➕ 직접 입력")

                sel_edit_lg = e_col1.selectbox("대회/리그명", edit_comp_options, index=edit_comp_options.index(curr_lg_val), key=f"edit_lg_sel_{sel_idx}")
                e_league = e_col1.text_input("새 대회명", value=curr_lg_val, key=f"edit_lg_custom_{sel_idx}") if sel_edit_lg == "➕ 직접 입력" else sel_edit_lg

                pos_list = ["FW", "MF", "DF", "GK"]
                curr_pos = str(target_row_data.get("포지션", target_row_data.get(df_injuries.columns[5], "MF")))
                e_pos = e_col2.selectbox("포지션", pos_list, index=pos_list.index(curr_pos) if curr_pos in pos_list else 1, key=f"edit_pos_{sel_idx}")

                e_name1, e_name2 = st.columns(2)
                e_kr = e_name1.text_input("한글명", value=str(target_row_data.get("선수한글명", target_row_data.get(df_injuries.columns[4], ""))), key=f"edit_kr_{sel_idx}")
                e_en = e_name2.text_input("영문명", value=str(target_row_data.get("선수영문명", target_row_data.get(df_injuries.columns[3], ""))), key=f"edit_en_{sel_idx}")

                e1, e2, e3, e4 = st.columns(4)
                e_start = e1.number_input("선발", min_value=0, value=safe_int(target_row_data.get("선발", target_row_data.get(df_injuries.columns[6], 0))), key=f"edit_start_{sel_idx}")
                e_sub = e2.number_input("교체", min_value=0, value=safe_int(target_row_data.get("교체", target_row_data.get(df_injuries.columns[7], 0))), key=f"edit_sub_{sel_idx}")
                e_goals = e3.number_input("골", min_value=0, value=safe_int(target_row_data.get("골", target_row_data.get(df_injuries.columns[8], 0))), key=f"edit_goals_{sel_idx}")
                e_assists = e4.number_input("도움", min_value=0, value=safe_int(target_row_data.get("도움", target_row_data.get(df_injuries.columns[9], 0))), key=f"edit_assists_{sel_idx}")

                eu1, eu2 = st.columns([1.1, 1.1])
                edit_auto_role = eu1.checkbox("⚡ 추천 등급으로 자동 변경", value=False, key=f"edit_auto_role_{sel_idx}")
                is_u21_edit = eu2.checkbox("🌱 21세 이하 (백업→유망주)", value=False, key=f"edit_u21_{sel_idx}")
                e_rec_role, e_s_pct, e_a_pct = calculate_player_role(e_start, e_sub, current_round, is_u21=is_u21_edit)
                st.info(f"📊 **{current_round}R 기준** | 선발 **{e_s_pct:.1f}%** · 출전 **{e_a_pct:.1f}%** → 추천 등급: **`{e_rec_role}`**")

                curr_role = str(target_row_data.get("역할", target_row_data.get(df_injuries.columns[10], "주전"))).strip()
                dynamic_role_options = ROLE_OPTIONS if curr_role in ROLE_OPTIONS else [curr_role] + ROLE_OPTIONS

                er_col1, er_col2 = st.columns(2)
                if edit_auto_role:
                    e_role = er_col1.selectbox("역할 (자동)", dynamic_role_options, index=dynamic_role_options.index(e_rec_role), key=f"edit_role_auto_{sel_idx}_{e_rec_role}")
                else:
                    e_role = er_col1.selectbox("역할", dynamic_role_options, index=dynamic_role_options.index(curr_role), key=f"edit_role_{sel_idx}")

                curr_reason = str(target_row_data.get("결장사유", target_row_data.get("사유", target_row_data.get(df_injuries.columns[11], "부상"))))
                e_reason = er_col2.selectbox("결장 사유", REASON_OPTIONS, index=REASON_OPTIONS.index(curr_reason) if curr_reason in REASON_OPTIONS else 0, key=f"edit_reason_{sel_idx}")
                e_note = st.text_input("특이사항", value=str(target_row_data.get("특이사항", target_row_data.get(df_injuries.columns[12], "-"))), key=f"edit_note_{sel_idx}")

                if st.button("🔄 정보 갱신하기", type="primary", use_container_width=True):
                    client = get_gspread_client()
                    if client:
                        try:
                            spreadsheet = client.open_by_key(spreadsheet_id)
                            ws_inj = spreadsheet.worksheet(injury_sheet_name)
                            updated_row_values = [
                                str(target_row_data.get("시즌", st.session_state.saved_season_val)),
                                e_league.strip(),
                                clean_team_name(target_team),
                                e_en.strip(), e_kr.strip(),
                                e_pos, e_start, e_sub, e_goals, e_assists,
                                e_role, e_reason, e_note.strip() if e_note.strip() else "-"
                            ]
                            ws_inj.update(f"A{sel_idx + 2}:M{sel_idx + 2}", [updated_row_values], value_input_option="USER_ENTERED")
                            time.sleep(0.3)
                            st.cache_data.clear()
                            st.success(f"🎉 [{e_kr or e_en}] 수정 완료!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"수정 실패: {e}")

                render_role_criteria_box()
            else:
                st.info(f"[{target_team} - {selected_comp}]에 수정할 선수가 없습니다.")

    elif crud_mode == "🗑️ 복귀":
        if not df_injuries.empty and team_col_name:
            filtered_df_rm = df_injuries[df_injuries[team_col_name].astype(str).str.strip() == str(target_team).strip()]
            if selected_comp != "전체 보기 (통합)" and league_col_name:
                filtered_df_rm = filtered_df_rm[filtered_df_rm[league_col_name].astype(str).str.strip() == str(selected_comp).strip()]

            if not filtered_df_rm.empty:
                player_options = []
                for idx, row in filtered_df_rm.iterrows():
                    lg_tag = row.get(league_col_name, "") if league_col_name else ""
                    kr = row.get("선수한글명", "")
                    en = row.get("선수영문명", "")
                    name_display = f"[{lg_tag}] {kr} ({en})" if kr and en else f"[{lg_tag}] {kr or en}"
                    player_options.append((idx, name_display, kr, en))

                default_rm_idx = 0
                pending_rm = st.session_state.pop("pending_rm_idx", None)
                if pending_rm is not None:
                    for opt_i, opt in enumerate(player_options):
                        if opt[0] == pending_rm:
                            default_rm_idx = opt_i
                            break

                sel_player_to_remove = st.selectbox(
                    "복귀한 선수 선택",
                    player_options,
                    index=default_rm_idx,
                    format_func=lambda x: x[1],
                    key="sel_remove_player"
                )
                del_all_comps = st.checkbox("모든 대회(리그+챔스 등)에서 한 번에 복귀(삭제)", value=True)

                if st.button("🚀 복귀 완료 (삭제)", type="primary", use_container_width=True):
                    client = get_gspread_client()
                    if client:
                        with st.spinner("삭제 중..."):
                            try:
                                spreadsheet = client.open_by_key(spreadsheet_id)
                                ws_inj = spreadsheet.worksheet(injury_sheet_name)
                                if del_all_comps:
                                    target_kr, target_en = sel_player_to_remove[2], sel_player_to_remove[3]
                                    team_all_rows = df_injuries[df_injuries[team_col_name].astype(str).str.strip() == str(target_team).strip()]
                                    rows_to_del = []
                                    for r_idx, r_val in team_all_rows.iterrows():
                                        r_kr = str(r_val.get("선수한글명", "")).strip()
                                        r_en = str(r_val.get("선수영문명", "")).strip()
                                        if (target_kr and r_kr == target_kr) or (target_en and r_en == target_en):
                                            rows_to_del.append(r_idx + 2)
                                    for sheet_row in sorted(rows_to_del, reverse=True):
                                        ws_inj.delete_rows(sheet_row)
                                else:
                                    ws_inj.delete_rows(sel_player_to_remove[0] + 2)
                                time.sleep(0.3)
                                st.cache_data.clear()

                                rm_norm = normalize_en_name(sel_player_to_remove[3])
                                st.session_state.scan_memo_returned = [
                                    r for r in st.session_state.scan_memo_returned
                                    if not (r["team"] == target_team and (r["idx"] == sel_player_to_remove[0] or (rm_norm and normalize_en_name(r["en_name"]) == rm_norm)))
                                ]
                                st.success(f"🎉 [{sel_player_to_remove[1]}] 복귀 처리 완료!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"삭제 실패: {e}")
            else:
                st.info(f"[{target_team} - {selected_comp}]에 등록된 선수가 없습니다.")

    elif crud_mode == "⚡ 복제":
        if not df_injuries.empty and team_col_name and league_col_name and team_competitions:
            src_comp = st.selectbox("가져올 원본 대회", team_competitions, key="clone_src_comp")
            clone_target_list = ["UCL", "UEL", "UECL", "PL", "EFL", "챔피언십", "Eredivisie", "에레디비지에", "컵대회"]
            for c in comp_options:
                if c not in clone_target_list and c not in ["전체 보기 (통합)", "➕ 직접 입력 (새 대회/리그)"]:
                    clone_target_list.append(c)
            clone_target_list.append("➕ 직접 입력")

            dst_comp_sel = st.selectbox("생성할 대상 대회", clone_target_list, key="clone_dst_comp")
            dst_comp = st.text_input("대상 대회명 입력", value="FA컵", key="clone_dst_custom") if dst_comp_sel == "➕ 직접 입력" else dst_comp_sel
            reset_stats = st.checkbox("출전/골/도움 스탯 0으로 초기화해서 복사", value=True)

            if st.button("🚀 명단 일괄 복제하기", type="primary", use_container_width=True):
                if not dst_comp.strip() or src_comp == dst_comp.strip():
                    st.warning("대상 대회를 올바르게 선택해 주세요.")
                else:
                    src_rows = df_injuries[
                        (df_injuries[team_col_name].astype(str).str.strip() == str(target_team).strip()) &
                        (df_injuries[league_col_name].astype(str).str.strip() == str(src_comp).strip())
                    ]
                    if not src_rows.empty:
                        client = get_gspread_client()
                        if client:
                            try:
                                spreadsheet = client.open_by_key(spreadsheet_id)
                                ws_inj = spreadsheet.worksheet(injury_sheet_name)
                                new_rows_to_append = []
                                for _, r in src_rows.iterrows():
                                    new_rows_to_append.append([
                                        str(r.get("시즌", st.session_state.saved_season_val)),
                                        dst_comp.strip(),
                                        clean_team_name(target_team),
                                        str(r.get("선수영문명", r.get(df_injuries.columns[3], ""))),
                                        str(r.get("선수한글명", r.get(df_injuries.columns[4], ""))),
                                        str(r.get("포지션", r.get(df_injuries.columns[5], "MF"))),
                                        0 if reset_stats else safe_int(r.get("선발", 0)),
                                        0 if reset_stats else safe_int(r.get("교체", 0)),
                                        0 if reset_stats else safe_int(r.get("골", 0)),
                                        0 if reset_stats else safe_int(r.get("도움", 0)),
                                        str(r.get("역할", r.get(df_injuries.columns[10], "주전"))),
                                        str(r.get("결장사유", r.get("사유", r.get(df_injuries.columns[11], "부상")))),
                                        str(r.get("특이사항", r.get(df_injuries.columns[12], "-")))
                                    ])
                                ws_inj.append_rows(new_rows_to_append, value_input_option="USER_ENTERED")
                                time.sleep(0.3)
                                st.cache_data.clear()
                                st.success(f"🎉 {len(new_rows_to_append)}명 복제 완료!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"복제 실패: {e}")
        else:
            st.info(f"[{target_team}]에 먼저 기본 대회 결장자를 1명 이상 등록해 주세요.")

    elif crud_mode == "🔄 등급갱신":
        st.caption(f"현재 설정된 **[{selected_comp}] {current_round}라운드** 기준으로 기존 선수의 역할을 한 번에 자동 갱신합니다.")
        if not df_injuries.empty and team_col_name:
            scope_choice = st.radio(
                "적용 범위 선택",
                [f"현재 팀만 ({target_team})", f"작업 바구니 ({len(active_teams)}개 팀)", f"현재 리그 전체 ({selected_comp})"],
                key="batch_role_scope"
            )
            keep_u21 = st.checkbox("🌱 기존 '유망주' 등급 유지 (백업 구간일 때 덮어쓰지 않음)", value=True, key="batch_keep_u21")

            target_df = df_injuries.copy()
            if selected_comp != "전체 보기 (통합)" and league_col_name:
                target_df = target_df[target_df[league_col_name].astype(str).str.strip() == str(selected_comp).strip()]

            if scope_choice.startswith("현재 팀만"):
                target_df = target_df[target_df[team_col_name].astype(str).str.strip() == str(target_team).strip()]
            elif scope_choice.startswith("작업 바구니"):
                target_df = target_df[target_df[team_col_name].astype(str).str.strip().isin(active_teams)]

            changes_preview = []
            batch_updates = []

            role_col_idx = df_injuries.columns.get_loc("역할") if "역할" in df_injuries.columns else 10
            role_col_letter = chr(65 + role_col_idx)

            for idx, row in target_df.iterrows():
                s_val = safe_int(row.get("선발", row.get(df_injuries.columns[6], 0)))
                sub_val = safe_int(row.get("교체", row.get(df_injuries.columns[7], 0)))
                curr_r = str(row.get("역할", row.get(df_injuries.columns[10], ""))).strip()
                is_u21_keep = keep_u21 and (curr_r == "유망주")
                new_r, _, _ = calculate_player_role(s_val, sub_val, current_round, is_u21=is_u21_keep)

                if curr_r != new_r:
                    p_name = str(row.get("선수한글명", "")).strip() or str(row.get("선수영문명", "")).strip()
                    t_name = str(row.get(team_col_name, "")).strip()
                    changes_preview.append({
                        "팀": t_name,
                        "선수": p_name,
                        "기록": f"{s_val}선/{sub_val}교",
                        "기존": curr_r,
                        "변경": new_r
                    })
                    batch_updates.append({
                        "range": f"{role_col_letter}{idx + 2}",
                        "values": [[new_r]]
                    })

            if changes_preview:
                st.warning(f"총 {len(target_df)}명 중 **{len(changes_preview)}명**의 등급이 변경됩니다.")
                st.dataframe(pd.DataFrame(changes_preview), use_container_width=True, hide_index=True, height=min(280, 42 + len(changes_preview) * 35))

                if st.button(f"⚡ {len(changes_preview)}명 등급 한 번에 적용하기", type="primary", use_container_width=True):
                    client = get_gspread_client()
                    if client:
                        with st.spinner("구글 시트에 일괄 반영 중..."):
                            try:
                                spreadsheet = client.open_by_key(spreadsheet_id)
                                ws_inj = spreadsheet.worksheet(injury_sheet_name)
                                ws_inj.batch_update(batch_updates, value_input_option="USER_ENTERED")
                                time.sleep(0.3)
                                st.cache_data.clear()
                                st.success(f"🎉 {len(changes_preview)}명의 등급이 {current_round}R 기준으로 자동 갱신되었습니다!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"일괄 갱신 실패: {e}")
                    else:
                        st.warning("구글 시트 연결 실패.")
            else:
                st.success(f"✅ 대상 {len(target_df)}명 모두 현재 {current_round}R 기준 등급과 일치합니다!")
        else:
            st.info("시트에 등록된 데이터가 없습니다.")

        render_role_criteria_box()

    elif crud_mode == "📸 사진스캔":
        st.caption(f"풋몹 '부상 및 출장 정지 선수' 캡처를 올리면 **[{selected_comp}]** 시트 명단과 자동 대조합니다.")

        available_models = []
        model_fetch_err = ""
        if st.session_state.gemini_api_key_mem:
            try:
                available_models = get_cached_gemini_models(st.session_state.gemini_api_key_mem)
            except Exception as me:
                model_fetch_err = str(me)

        ms_c1, ms_c2 = st.columns([2.1, 1.1])
        if st.session_state.gemini_last_ok_model:
            sec_txt = f" ({st.session_state.gemini_last_ok_sec:.2f}초)" if st.session_state.gemini_last_ok_sec is not None else ""
            ms_c1.success(f"🤖 사용 모델: **{st.session_state.gemini_last_ok_model}**{sec_txt}")
        elif available_models:
            ms_c1.info(f"🤖 지원 모델 {len(available_models)}개 확인됨 · 우측 **[⚡ 속도 체크]**를 눌러 빠른 모델을 자동 선택하세요.")
        else:
            ms_c1.caption("🤖 지원 모델 목록 대기 중 (API 키를 확인하세요)")

        if ms_c2.button("⚡ 속도 체크", key="gemini_speed_test_btn", use_container_width=True, help="전 세대 대표 모델(최대 15개)의 응답 속도를 동시에 측정해 가장 빠른 정상 모델을 선택합니다."):
            if not st.session_state.gemini_api_key_mem:
                st.warning("먼저 아래 설정에 Gemini API 키를 입력해 주세요.")
            else:
                with st.spinner("전 세대 지원 모델 응답 속도 동시 측정 중 (약 3~10초)..."):
                    try:
                        models_now = get_cached_gemini_models(st.session_state.gemini_api_key_mem, force_refresh=True)
                        if not models_now:
                            st.warning("사용 가능한 Gemini 모델을 찾지 못했습니다.")
                        else:
                            spd_rows, ok_order, failed_list, fastest = benchmark_gemini_models(
                                st.session_state.gemini_api_key_mem,
                                models_now,
                                max_test=15
                            )
                            st.session_state.gemini_speed_results = spd_rows
                            st.session_state.gemini_ok_models_order = ok_order
                            st.session_state.gemini_failed_models = failed_list
                            if fastest:
                                st.session_state.gemini_last_ok_model = fastest["모델명"]
                                st.session_state.gemini_last_ok_sec = fastest["속도(초)"]
                            else:
                                st.session_state.gemini_last_ok_model = ""
                                st.session_state.gemini_last_ok_sec = None
                            st.rerun()
                    except Exception as se:
                        st.error(f"속도 체크 실패: {se}")

        if st.session_state.gemini_speed_results:
            ok_cnt = sum(1 for r in st.session_state.gemini_speed_results if r.get("상태") == "✅ 정상")
            err_cnt = len(st.session_state.gemini_speed_results) - ok_cnt
            if ok_cnt == 0:
                st.error(f"⚠️ 테스트한 {len(st.session_state.gemini_speed_results)}개 모델이 모두 오류/지연 상태입니다. 잠시 후 다시 시도하거나 API 키 할당량을 확인해 주세요.")
            else:
                st.caption(f"📊 속도 측정 결과 — 정상 **{ok_cnt}개** · 오류/지연 **{err_cnt}개** (빠른 순 정렬)")
            st.dataframe(
                pd.DataFrame(st.session_state.gemini_speed_results),
                use_container_width=True,
                hide_index=True,
                height=min(240, 42 + len(st.session_state.gemini_speed_results) * 35)
            )

        if model_fetch_err:
            st.caption(f"⚠️ 모델 목록 조회 실패: {model_fetch_err}")

        with st.expander("⚙️ Gemini API / 모델 설정", expanded=(not bool(st.session_state.gemini_api_key_mem))):
            api_input = st.text_input(
                "Gemini API Key",
                value=st.session_state.gemini_api_key_mem,
                type="password",
                placeholder="AIza... (Secrets에 GEMINI_API_KEY 등록 시 자동 입력됨)",
                key="gemini_api_key_input"
            )
            st.session_state.gemini_api_key_mem = api_input.strip()

            def _sync_auto_model():
                st.session_state["gemini_auto_mode"] = st.session_state.get("gemini_auto_mode_chk", True)

            st.checkbox(
                "🔄 오류 시 지원 모델 자동 전환 (권장)",
                value=st.session_state["gemini_auto_mode"],
                key="gemini_auto_mode_chk",
                on_change=_sync_auto_model
            )

            auto_label = "⚡ 자동 선택 (속도 체크 1순위 / 빠른 모델 우선)"
            sel_options = [auto_label] + available_models
            curr_pref = st.session_state.gemini_model_mem if st.session_state.gemini_model_mem in available_models else auto_label
            pm_c1, pm_c2 = st.columns([2.2, 0.9])
            chosen_model = pm_c1.selectbox(
                "우선 사용할 모델 (현재 키 지원 목록)",
                sel_options,
                index=sel_options.index(curr_pref),
                key="gemini_pref_model_sel"
            )
            st.session_state.gemini_model_mem = "" if chosen_model == auto_label else chosen_model

            pm_c2.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if pm_c2.button("🔄 새로고침", key="gemini_refresh_models_btn", use_container_width=True):
                if st.session_state.gemini_api_key_mem:
                    try:
                        get_cached_gemini_models(st.session_state.gemini_api_key_mem, force_refresh=True)
                        st.session_state.gemini_speed_results = []
                        st.session_state.gemini_ok_models_order = []
                        st.session_state.gemini_failed_models = []
                        st.rerun()
                    except Exception as re_err:
                        st.error(f"갱신 실패: {re_err}")

        scan_team_choices = ["(선택 안 함)"] + team_options
        def_home_team = active_teams[0] if len(active_teams) >= 1 and active_teams[0] in scan_team_choices else "(선택 안 함)"
        def_away_team = active_teams[1] if len(active_teams) >= 2 and active_teams[1] in scan_team_choices else "(선택 안 함)"

        sc_t1, sc_t2 = st.columns(2)
        scan_home_team = sc_t1.selectbox(
            "🏠 사진 왼쪽 팀 (홈)",
            scan_team_choices,
            index=scan_team_choices.index(def_home_team),
            key="scan_home_team_sel"
        )
        scan_away_team = sc_t2.selectbox(
            "✈️ 사진 오른쪽 팀 (원정)",
            scan_team_choices,
            index=scan_team_choices.index(def_away_team),
            key="scan_away_team_sel"
        )

        uploaded_img = st.file_uploader(
            "풋몹 부상자 캡처 업로드 (PNG / JPG / WEBP)",
            type=["png", "jpg", "jpeg", "webp"],
            key="fotmob_scan_uploader"
        )

        if uploaded_img is not None:
            st.image(uploaded_img, use_container_width=True)

        if st.button("🔍 사진 분석 & 시트와 대조하기", type="primary", use_container_width=True):
            if not st.session_state.gemini_api_key_mem:
                st.warning("위 [⚙️ Gemini API / 모델 설정]에 Gemini API 키를 입력해 주세요.")
            elif uploaded_img is None:
                st.warning("먼저 캡처 이미지를 업로드해 주세요.")
            elif scan_home_team == "(선택 안 함)" and scan_away_team == "(선택 안 함)":
                st.warning("대조할 홈팀 또는 원정팀을 최소 1개 이상 선택해 주세요.")
            elif scan_home_team == scan_away_team:
                st.warning("홈팀과 원정팀이 같습니다. 서로 다른 팀을 선택하거나 한쪽을 '(선택 안 함)'으로 두세요.")
            else:
                with st.spinner("지원 모델로 사진 분석 및 시트 대조 중..."):
                    try:
                        ordered_candidates = build_ordered_gemini_candidates(
                            st.session_state.gemini_api_key_mem,
                            available_models=available_models
                        )

                        parsed, used_model, elapsed_sec, tried_logs, new_failed = analyze_fotmob_screenshot_auto(
                            uploaded_img.getvalue(),
                            uploaded_img.type or "image/png",
                            st.session_state.gemini_api_key_mem,
                            ordered_candidates,
                            max_attempts=10 if st.session_state.gemini_auto_mode else 1
                        )
                        st.session_state.gemini_last_ok_model = used_model
                        st.session_state.gemini_last_ok_sec = round(elapsed_sec, 2)
                        if new_failed:
                            cur_failed = list(st.session_state.get("gemini_failed_models", []))
                            for nf in new_failed:
                                if nf not in cur_failed:
                                    cur_failed.append(nf)
                            st.session_state.gemini_failed_models = cur_failed

                        all_missing, all_returned, all_matched = [], [], []

                        if scan_home_team != "(선택 안 함)":
                            m_h, r_h, ok_h = compare_scan_with_sheet(parsed["home"], scan_home_team, "홈", selected_comp)
                            all_missing.extend(m_h)
                            all_returned.extend(r_h)
                            all_matched.extend(ok_h)

                        if scan_away_team != "(선택 안 함)":
                            m_a, r_a, ok_a = compare_scan_with_sheet(parsed["away"], scan_away_team, "원정", selected_comp)
                            all_missing.extend(m_a)
                            all_returned.extend(r_a)
                            all_matched.extend(ok_a)

                        st.session_state.scan_memo_missing = all_missing
                        st.session_state.scan_memo_returned = all_returned
                        st.session_state.scan_memo_matched = all_matched
                        st.session_state.active_scan_item_id = None

                        st.success(
                            f"분석 완료! 신규 누락 **{len(all_missing)}명** · 복귀 의심 **{len(all_returned)}명** · 일치 **{len(all_matched)}명** "
                            f"| 사용 모델: `{used_model}` ({elapsed_sec:.2f}초)"
                        )
                        if tried_logs:
                            st.caption(f"ℹ️ 앞선 모델 오류로 자동 전환됨: {', '.join(tried_logs)}")
                    except Exception as e:
                        st.error(f"스캔 실패: {e}")

        render_scan_memo_bar(key_prefix="scan_tab")

        ret_list = st.session_state.get("scan_memo_returned", [])
        if ret_list:
            with st.container(border=True):
                st.markdown(f"**✅ 복귀 의심 ({len(ret_list)}명 — 시트엔 있으나 사진에 없음)**")
                for ri, r_item in enumerate(ret_list):
                    rc1, rc2 = st.columns([2.2, 1.0])
                    disp_name = f"{r_item['kr_name']} ({r_item['en_name']})" if r_item['kr_name'] and r_item['en_name'] else (r_item['kr_name'] or r_item['en_name'])
                    rc1.markdown(f"<div style='font-size:12px; padding-top:6px;'><b>[{r_item['team']}]</b> {disp_name}</div>", unsafe_allow_html=True)
                    rc2.button(
                        "🗑️ 복귀창 열기",
                        key=f"ret_open_{ri}_{r_item['team']}_{r_item['idx']}",
                        on_click=_load_returned_player_to_rm,
                        args=(r_item["team"], r_item["idx"]),
                        use_container_width=True
                    )

        ok_list = st.session_state.get("scan_memo_matched", [])
        if ok_list:
            matched_summary = ", ".join([f"[{x['team']}] {x['kr_name'] or x['en_name']}" for x in ok_list])
            st.caption(f"✔️ 이미 시트에 등록됨 ({len(ok_list)}명): {matched_summary}")

st.markdown("---")
# =========================================================
# === [PART 4] 좌/우 2단 분할 (좌: 선수 관리 / 우: 실시간 인포그래픽) & 원본 표 ===
# =========================================================
col_left, col_right = st.columns([1.0, 1.35], gap="large")

# --- 좌측: 상시 열림 선수 관리 패널 ---
with col_left:
    st.markdown("### 🛠️ 선수 관리 (상시 열림)")
    edit_team_candidates = active_teams + [t for t in team_options if t not in active_teams]
    selected_team = st.selectbox(
        "작업할 대상 팀 선택",
        edit_team_candidates,
        index=0,
        format_func=lambda t: f"{t} [바구니]" if t in active_teams else t,
        key="crud_target_team"
    )
    render_crud_panel(selected_team)

# --- 우측: 실시간 인포그래픽 & 경기별 복사 패널 ---
with col_right:
    st.markdown(f"### 📋 [{selected_comp}] 실시간 리포트 ({len(active_teams)}개 팀)")

    tab_blog, tab_cafe = st.tabs([
        "📝 네이버 블로그용 (매치업 / 일괄 복사)",
        "🎨 카페/SNS용 (매치업 합본 / 전체 ZIP)"
    ])

    # --- 탭 1: 네이버 블로그용 ---
    with tab_blog:
        if work_mode == "🤝 매치업(홈 vs 원정) 묶음 모드":
            st.caption("왼쪽에서 작업 중인 팀의 경기가 자동으로 펼쳐집니다. 경기별로 바로 복사하거나 맨 아래에서 전체 복사하세요.")
            all_matchup_htmls = []

            for m_idx, pair in enumerate(matchup_list):
                pair_htmls = []
                pair_total_rows = 0
                for t_name in pair:
                    sub_df, conf_p, doubt_p = get_team_injury_data(df_injuries, team_col_name, league_col_name, t_name, selected_comp)
                    pair_total_rows += len(sub_df)
                    pair_htmls.append(generate_naver_injury_infographic(t_name, inj_league_title, conf_p, doubt_p))

                combined_pair_html = combine_naver_infographics(pair_htmls)
                all_matchup_htmls.append(combined_pair_html)
                match_title = " vs ".join(pair)
                is_editing_match = selected_team in pair

                with st.expander(f"⚽ 매치업 {m_idx + 1}: [{match_title}] — 결장/의심 총 {pair_total_rows}명", expanded=is_editing_match):
                    est_height = min(980, max(480, 320 * len(pair) + pair_total_rows * 45))
                    render_clipboard_component(
                        combined_pair_html,
                        f"t5_clip_match_{m_idx}",
                        height=est_height,
                        button_label=f"📋 [{match_title}] 홈+원정 표 한 번에 복사 (Ctrl+V)"
                    )

            if len(all_matchup_htmls) > 1:
                st.markdown("---")
                with st.expander(f"🚀 [전체 {len(all_matchup_htmls)}경기] 블로그 표 통째로 한 번에 복사하기", expanded=False):
                    mega_html = combine_naver_infographics(all_matchup_htmls)
                    render_clipboard_component(
                        mega_html,
                        "t5_clip_match_all",
                        height=680,
                        button_label=f"📋 전체 {len(all_matchup_htmls)}경기 ({len(active_teams)}개 팀) 표 통째로 원클릭 복사"
                    )

        else:
            st.caption("선택한 여러 팀의 텍스트 표를 한 번에 복사하거나, 아래에서 팀별로 개별 복사할 수 있습니다.")
            multi_htmls = []
            total_rows_multi = 0
            team_html_map = {}

            for t_name in active_teams:
                sub_df, conf_p, doubt_p = get_team_injury_data(df_injuries, team_col_name, league_col_name, t_name, selected_comp)
                total_rows_multi += len(sub_df)
                t_html = generate_naver_injury_infographic(t_name, inj_league_title, conf_p, doubt_p)
                multi_htmls.append(t_html)
                team_html_map[t_name] = (t_html, len(sub_df))

            combined_all_html = combine_naver_infographics(multi_htmls)
            est_all_height = min(980, max(540, 260 * len(active_teams) + total_rows_multi * 40))
            render_clipboard_component(
                combined_all_html,
                "t5_clip_multi_all",
                height=est_all_height,
                button_label=f"📋 선택한 {len(active_teams)}개 팀 ({', '.join(active_teams)}) 표 한 번에 통째로 복사"
            )

            if len(active_teams) > 1:
                st.markdown("---")
                for idx_t, t_name in enumerate(active_teams):
                    t_html, r_cnt = team_html_map[t_name]
                    with st.expander(f"📌 [{t_name}] 단독 복사 ({r_cnt}명)", expanded=(t_name == selected_team)):
                        render_clipboard_component(
                            t_html,
                            f"t5_clip_single_{idx_t}",
                            height=max(420, 280 + r_cnt * 45),
                            button_label=f"📋 [{t_name}] 단독 복사"
                        )

    # --- 탭 2: 카페/SNS용 ---
    with tab_cafe:
        st.caption("전체 팀 PNG를 ZIP 파일로 한 번에 받거나, 아래에서 경기/팀별로 원클릭 복사할 수 있습니다.")

        cafe_html_cache = {}
        cafe_row_cache = {}
        cafe_logo_badge_cache = {}
        all_cafe_pairs = []

        for t_name in active_teams:
            sub_df, conf_p, doubt_p = get_team_injury_data(df_injuries, team_col_name, league_col_name, t_name, selected_comp)
            matched_logo_id = find_team_logo_id(t_name, logo_map)
            team_logo_base64 = get_logo_base64_src(matched_logo_id) if matched_logo_id else ""

            t_cafe_html = generate_cafe_dark_infographic(
                t_name, inj_league_title, conf_p, doubt_p, logo_src=team_logo_base64
            )
            cafe_html_cache[t_name] = t_cafe_html
            cafe_row_cache[t_name] = len(sub_df)
            cafe_logo_badge_cache[t_name] = "🛡️ 로고 연동" if team_logo_base64 else "⚠️ 로고 미등록"
            all_cafe_pairs.append((t_name, t_cafe_html))

        # 1) 전체 팀 PNG ZIP 일괄 다운로드 버튼
        if len(all_cafe_pairs) > 0:
            render_cafe_bulk_zip_component(all_cafe_pairs, "t5_cafe_bulk_zip", height=85)

        st.markdown("---")

        # 2) 매치업별 / 팀별 출력
        if work_mode == "🤝 매치업(홈 vs 원정) 묶음 모드":
            for m_idx, pair in enumerate(matchup_list):
                match_title = " vs ".join(pair)
                pair_rows = sum(cafe_row_cache.get(t, 0) for t in pair)
                is_editing_match = selected_team in pair

                with st.expander(f"🎨 매치업 {m_idx + 1}: [{match_title}] 다크 카드 — 총 {pair_rows}명 결장", expanded=is_editing_match):
                    split_view = st.checkbox("팀별 개별 카드로 따로 보기", value=False, key=f"cafe_split_{m_idx}")

                    if not split_view and len(pair) == 2:
                        combined_dark_html = f"""
                        <div style="display: flex; flex-direction: column; gap: 18px; background: #0b1120; padding: 6px;">
                            {cafe_html_cache[pair[0]]}
                            {cafe_html_cache[pair[1]]}
                        </div>
                        """
                        est_h = min(1350, max(820, 720 + pair_rows * 75))
                        render_cafe_image_component(
                            combined_dark_html,
                            f"t5_clip_cafe_match_{m_idx}",
                            height=est_h,
                            team_name=f"{pair[0]}_vs_{pair[1]}"
                        )
                    else:
                        for sub_i, t_name in enumerate(pair):
                            st.markdown(f"**[{t_name}]** ({cafe_row_cache[t_name]}명 · {cafe_logo_badge_cache[t_name]})")
                            dyn_h = max(580, 380 + cafe_row_cache[t_name] * 75)
                            render_cafe_image_component(
                                cafe_html_cache[t_name],
                                f"t5_clip_cafe_ind_{m_idx}_{sub_i}",
                                height=dyn_h,
                                team_name=t_name
                            )
        else:
            for idx_c, t_name in enumerate(active_teams):
                r_cnt = cafe_row_cache[t_name]
                badge = cafe_logo_badge_cache[t_name]
                with st.expander(f"🎨 [{t_name}] 다크 스카우팅 카드 ({r_cnt}명 · {badge})", expanded=(t_name == selected_team)):
                    dyn_h = max(580, 380 + r_cnt * 75)
                    render_cafe_image_component(
                        cafe_html_cache[t_name],
                        f"t5_clip_cafe_multi_{idx_c}",
                        height=dyn_h,
                        team_name=t_name
                    )

# =========================================================
# 🔍 하단: 작업 바구니 팀들의 시트 원본 데이터 모아보기
# =========================================================
st.markdown("---")
with st.expander(f"🔍 시트에 저장된 원본 데이터 표 보기 (작업 바구니 {len(active_teams)}개 팀)", expanded=False):
    if not df_injuries.empty and team_col_name:
        basket_df = df_injuries[df_injuries[team_col_name].astype(str).str.strip().isin(active_teams)]
        if selected_comp != "전체 보기 (통합)" and league_col_name:
            basket_df = basket_df[basket_df[league_col_name].astype(str).str.strip() == str(selected_comp).strip()]
        if not basket_df.empty:
            st.dataframe(basket_df, use_container_width=True, hide_index=True)
        else:
            st.info(f"💡 선택하신 팀들의 [{selected_comp}] 대회에 등록된 부상/결장 선수 데이터가 없습니다.")
    else:
        st.info("시트에 등록된 데이터가 없습니다.")
