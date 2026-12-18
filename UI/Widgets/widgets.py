# -*- coding: utf-8 -*-
# c:\boatrace\UI\Widgets\widgets.py

from __future__ import annotations
import os, math
import tkinter as tk
from pathlib import Path
from PIL     import Image, ImageTk

from Custum_func import cFr, cLbl, cBtn, cCvs
# ==============================================================================
GUI, MUI, HNH      = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy"
GR, SD, RD, RA, BD = "groove", "solid", "ridge", "raised", "bold"
ALL, CT            = "nsew", "center"
HDR_COLOR          = "#2B4A7A"

WEATHER_DIR     = r"C:\boatrace\tmp\Icons\weather_icon"
H_TYPE_ICON_DIR = r"C:\boatrace\tmp\Icons\held_type_icon"
PLAYER_IMG_DIR  = Path(r"C:\boatrace\tmp\assets\players")
ICON_CACHE      = {}
PLAYER_IMG_CACHE:dict[tuple[int,int,int], "ImageTk.PhotoImage"] = {}
IMG_CACHE:       dict[tuple[int,int,int], "ImageTk.PhotoImage"] = {}

# ----------------------------
def _wid(s:str):

    hair = "\u200A"
    return hair.join(list(s))

#  ============================== グラフ表示 ===================================

def framing_graph( self, frame, order, rows1, rows2=None, s_lane=0, W=259, H=266):
    #---------------
    def nz(v):
        try:    return float(v)
        except: return 0.0
    #---------------
    def create_bar(ys, ye, x1, x2, x3, col1, col2, col3, edge, ol=None):
        cv._crRct(              0, ys, x1, ye, fill=col3, outL=edge,  W=1)
        if x2 != x1: cv._crRct(x1, ys, x2, ye, fill=col2, outL=edge,  W=1)
        if x3 != x2: cv._crRct(x2, ys, x3, ye, fill=col1, outL=edge,  W=1)
        if ol:       cv._crRct( 0, ys, x3, ye,            outL=ol[0], W=ol[1])
    #---------------
    for w in frame.winfo_children(): w.destroy()

    color1   = "#f5eaa5" ;colorA   = "#e4e7db"
    color2   = "#33EE33" ;colorB   = "#CCF8CC"
    color3   = "#2A62FF" ;colorC   = "#92ADFF"
    EDGE1    = "#000010" ;EDGE2    = "#689d9b"
    lane_col = "#7dd8f6" ;subj_col = "#8ddde9"

    on_mark   = getattr(self, "on_mark",   None)
    rows2     = getattr(self, "overall",   None) if not rows2 else rows2
    is_absent = getattr(self, "is_absent", [])
    cv        = cCvs(frame, W=W, H=H) ;cv.place(x=-2, y=-2)
    lane_H    = H // 6
    s_frno    = order[s_lane -1] if s_lane else None

    for lane in range(1,7):

        sL = (lane -1) *lane_H +2
        eL = sL +lane_H

        cv.create_rectangle(0, sL, W, eL, fill=(subj_col if lane == s_lane else lane_col))

        cv.create_line(   1, sL,  W+1, sL, fill="#8e9cab", width=1) # lane区切り線
        cv.create_line(   1, sL,    1, eL, fill="#a8a8a8", width=1) # 始端線
        cv.create_line(W//2, sL, W//2, eL, fill="#03b5e2", width=1) # 中央線

        frno     = order[lane -1]
        own_rows = rows1[frno  ]
        own_rows = rows1[frno  ]["own"] if rows1[frno].get("own", None) else rows1
        oth_rows = rows1[s_frno]["oth"] if s_lane else None
        o_a_rows = rows2[lane]["rate"]  if rows2 else None

        if frno in is_absent: continue

        if on_mark:
            ys = sL +3
            for m_lane in range(1,7):
                m_frno = order[m_lane -1]

                if m_frno == frno:
                    data  = rows2 if lane == s_lane or on_mark == 2 else own_rows
                    rate1 = nz(data[lane]["rate"][1]) *W
                    rate2 = nz(data[lane]["rate"][2]) *W +rate1
                    rate3 = nz(data[lane]["rate"][3]) *W +rate2

                    c1,c2,c3 = color1, color2, color3
                    edge, ol = EDGE1, None
                else:
                    rate1 = nz(rows1[m_frno]["oth"][m_lane][lane][1]) *W
                    rate2 = nz(rows1[m_frno]["oth"][m_lane][lane][2]) *W +rate1
                    rate3 = nz(rows1[m_frno]["oth"][m_lane][lane][3]) *W +rate2

                    c1,c2,c3 = colorA, colorB, colorC
                    oa_total = o_a_rows[1] +o_a_rows[2] +o_a_rows[3]
                    if not ( (lane == 6 and m_lane in (1,2,3)) or
                             (lane in (1,2,3) and m_lane == 6)        ):
                        edge, ol = EDGE2, [( "red"  if rate3 < oa_total *0.65*W else
                                             "blue" if rate3 > oa_total *1.25*W else EDGE2 ), 1]

                ye  = ys +( 8 if m_frno == frno else 4 )
                create_bar(ys, ye, rate1, rate2, rate3, c1, c2, c3, edge, ol)
                ys +=      10 if m_frno == frno else 6

        else:
            edge, ol = EDGE1, None
            if s_lane in [0, lane]:
                rate1 = nz(own_rows[lane]["rate"][1]) *W
                rate2 = nz(own_rows[lane]["rate"][2]) *W +rate1
                rate3 = nz(own_rows[lane]["rate"][3]) *W +rate2
            else:
                rate1 = nz(oth_rows[s_lane][lane][1]) *W
                rate2 = nz(oth_rows[s_lane][lane][2]) *W +rate1
                rate3 = nz(oth_rows[s_lane][lane][3]) *W +rate2

                if s_lane != 0:
                    oa_total = o_a_rows[1] +o_a_rows[2] +o_a_rows[3]
                    if not ( (lane == 6 and s_lane in (1,2,3)) or
                             (lane in (1,2,3) and s_lane == 6)        ):
                        edge, ol = EDGE1, ( ["red", 1] if rate3 < oa_total *0.65*W else
                                            ["blue",2] if rate3 > oa_total *1.25*W else None )

            ys   = sL +15
            ye   = ys +11

            create_bar(ys, ye, rate1, rate2, rate3, color1, color2, color3, edge, ol)

            if rows2:
                rateA = nz(rows2[lane]["rate"][1]) *W
                rateB = nz(rows2[lane]["rate"][2]) *W +rateA
                rateC = nz(rows2[lane]["rate"][3]) *W +rateB
                ys2 = ye  +1
                ye2 = ys2 +6

            create_bar(ys2, ye2, rateA, rateB, rateC, colorA, colorB, colorC, EDGE2, None)

# =========================== スリット図表示 ===================================
def framing_figure(self, fig_frame:tk.Frame, frame_order:list, rowA:dict=None, rowB:dict=None):

    # --------------
    def load_scaled_boat(lane:int, target_w):

        key      = (lane, target_w)
        if key in fig_boat_imgs: return fig_boat_imgs[key]

        fname    = f"boat{lane}.png"
        fpath    = os.path.join(base_dir, fname)
        img      = tk.PhotoImage(file=fpath)
        base_w   = img.width()
        img      = Image.open(fpath).convert("RGBA")
        w0, h0   = img.size
        target_h = max(1, int(h0 *(target_w / w0))) -4
        pil      = img.resize((target_w, target_h), Image.LANCZOS)
        tkimg    = ImageTk.PhotoImage(pil)

        fig_boat_imgs[key] = tkimg

        return tkimg
    # --------------
    for w in fig_frame.winfo_children(): w.destroy()

    adW          = 24 if rowB else 0
    W, H, row_h  = 256, 264, 44
    cv           = tk.Canvas(fig_frame, width=W + adW, height=H) ; cv.place(x=-2, y=-1)

    if not hasattr(fig_frame, "_img_refs"    ): fig_frame._img_refs     = []
    if not hasattr(fig_frame, "fig_boat_imgs"): fig_frame.fig_boat_imgs = {} 

    base_dir      = r"C:\boatrace\tmp\Icons\slit_figure"
    bg_path       = os.path.join(base_dir, "bg.jpg")
    img           = Image.open(bg_path).convert("RGB")
    img           = img.resize((W+adW, H), Image.LANCZOS)
    bg_img        = ImageTk.PhotoImage(img)
    fig_boat_imgs = fig_frame.fig_boat_imgs

    fig_frame._img_refs.append(bg_img) 
    cv.create_image(0, 0, image=bg_img, anchor="nw")

    sec_range  = [ -6, -5, -4, -3, -2, -1, 1, 1.5]
    px_per_sec = W / 0.75
    zero_x     = px_per_sec*0.6 +adW
    target_w   = int(px_per_sec *0.15)

    for k in sec_range:
        x = zero_x +(k *0.1 *px_per_sec)
        cv.create_line(x, 0, x, H, fill="#00ceff", width=1)       # 0.1秒線

    cv.create_line(zero_x, 0, zero_x, H, fill="#d58b36", width=1) # ｽﾘｯﾄﾗｲﾝ

    cv._drag_data = {"item":None, "x":0, "lane":None}
    cv._init_data = {}
    #---------------
    def on_press(event):
        item = cv.find_withtag("current")
        if item:
            tags = cv.gettags(item[0])
            for t in tags:
                if t.startswith("boat_"):
                    cv._drag_data["item"] = item[0]
                    cv._drag_data["x"]    = event.x
                    cv._drag_data["lane"] = int(t.split("_")[1])
                    break
    #---------------
    def on_motion(event):
        item = cv._drag_data.get("item")
        if item:
            dx   = event.x -cv._drag_data["x"]
            lane = cv._drag_data["lane"]

            cv.move(item, dx, 0)
            cv._drag_data["x"] = event.x

            right_x = cv.coords(item)[0]
            new_st  = (zero_x +5 -right_x) / px_per_sec
            item_1  = cv.find_withtag(f"text1_{lane}")
            item_2  = cv.find_withtag(f"text2_{lane}")

            if item_1:                           # --- ST値(text1)の更新表示
                txt  = f"{new_st:.2f}"[1:] if new_st >= 0 else f"{new_st:.2f}"[2:]
                fill = "red" if new_st < 0 else "black"
                cv.itemconfig(item_1[0], text=_wid(list(txt)), fill=fill)

            if item_2 and lane in cv._init_data: # --- 加減値(text2)の更新表示
                init_v  = cv._init_data[lane]["st"]
                init_st = float(init_v) if init_v != "" else 0.47
                st      = new_st -init_st
                val     = int(round(st *100))
                opt     = ( dict(text="",                    fill="black") if val == 0 else
                            dict(text=_wid(list(f"+{val}")), fill="red")   if val  > 0 else
                            dict(text=_wid(list(f"{val}")),  fill="blue")                   )
                cv.itemconfig(item_2[0], **opt)
    #---------------
    def on_release(event):
        item = cv._drag_data.get("item")
        if item:
            lane    = cv._drag_data["lane"]
            right_x = cv.coords(item)[0]
            new_st  = (zero_x +5 -right_x) / px_per_sec
            frno    = frame_order[lane-1]

            if rowA and frno in rowA:
                rowA[frno] = str(round(new_st, 2))

            cv._drag_data = {"item":None, "x":0, "lane":None}
    #---------------
    def reset_slit():
        if not cv._init_data: return
        for lane, init in cv._init_data.items():
            frno = frame_order[lane-1]

            if rowA and frno in rowA:
                rowA[frno] = init["st"]

            boat_item = cv.find_withtag(f"boat_{lane}")
            if boat_item:
                cy = (lane -1)*row_h +(row_h // 2) +3
                cv.coords(boat_item[0], init["right_x"], cy)

            item_1 = cv.find_withtag(f"text1_{lane}")
            item_2 = cv.find_withtag(f"text2_{lane}")

            if item_1:
                cv.itemconfig(item_1[0], text=_wid(list(init["txt"])), fill=init["fill"])
            if item_2:
                cv.itemconfig(item_2[0], text="", fill=init["fill"])
    #---------------
    fig_frame.reset_figure = reset_slit

    if rowA:
        cv.tag_bind("draggable", "<ButtonPress-1>", on_press)
        cv.tag_bind("draggable", "<B1-Motion>", on_motion)
        cv.tag_bind("draggable", "<ButtonRelease-1>", on_release)
        cv.tag_bind("draggable", "<Enter>", lambda e: cv.config(cursor="sb_h_double_arrow"))
        cv.tag_bind("draggable", "<Leave>", lambda e: cv.config(cursor=""))

    for lane in range(1, 7):

        frno = frame_order[lane-1]
        v    = rowA[frno] if rowA else rowB[frno]["st"]

        if v == None or frno in self.is_absent: continue

        st        = float(v) if v != "" else 0.47
        right_x   = zero_x -(st *px_per_sec) +5
        boat_img  = load_scaled_boat(frno, target_w)
        cy        = (lane -1) *row_h +row_h // 2 +3
        boat_tags = (f"boat_{lane}", "draggable") if rowA else (f"boat_{lane}",)

        fig_frame._img_refs.append(boat_img) 

        cv.create_image(right_x, cy, image=boat_img, anchor="e", tags=boat_tags)

        txt  = " ー" if v == "" else f"{st:.2f}"[1:] if st >= 0 else f"{st:.2f}"[2:]
        fill = "red" if st < 0 or st >= 0.20 else "#0000FF" if st <= 0.12 else "black"

        cv.create_text( 238+adW, (lane-1)*44+22, text=_wid(list(txt)), fill=fill,
                                          font=(GUI,10,BD), tags=(f"text1_{lane}",) )
        cv.create_text( 215+adW, (lane-1)*44+23, text="",              fill=fill,
                                          font=(GUI, 9,BD), tags=(f"text2_{lane}",) )
        cv._init_data[lane] = {"st":v, "right_x":right_x, "txt":txt, "fill":fill}

        if rowB and rowB[frno]["opt"]:
            opt = rowB[frno]["opt"]
            cv.create_text(15, (lane-1)*44+22, anchor="w", **opt)

# ========================= 天気・風向アイコン表示 =============================
def framing_weather(self, fr_wthr:tk.Frame, fr_wdir:tk.Frame, rows:dict):

    # --------------
    def _center_fit_rgba(pil_img: Image.Image, size=(42, 42)):

        w0, h0 = pil_img.size
        W, H   = size
        scale  = min(W / max(1, w0), H / max(1, h0))
        nw, nh = max(1, int(w0 * scale)), max(1, int(h0 * scale))
        img    = pil_img.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
        canvas.paste(img, ((W - nw) // 2, (H - nh) // 2), img)

        return canvas
    # --------------
    def _photo_cached(path:str, angle:float|None, size=(42, 42)):

        key = (path, round(angle or 0.0, 2), size[0], size[1])
        if key in ICON_CACHE: return ICON_CACHE[key]

        basename = os.path.basename(path).lower()
        if "arrow" in basename and angle is not None:
            arrow_px = 32
            base     = Image.open(path).convert("RGBA").resize((arrow_px, arrow_px),
                                                               Image.LANCZOS)
            pad      = int(arrow_px * 2.2)
            tmp      = Image.new("RGBA", (pad, pad), (0, 0, 0, 0))
            tmp.paste(base, ((pad -arrow_px) // 2, (pad -arrow_px) // 2), base)

            rot      = tmp.rotate(angle, resample=Image.BICUBIC, expand=True)
            W, H     = size
            cx, cy   = rot.size[0] / 2, rot.size[1] / 2
            left     = max(0, cx - W / 2) ; top = max(0, cy - H / 2)
            crop     = rot.crop((left, top, left + W, top + H))
            tkimg    = ImageTk.PhotoImage(crop)
            ICON_CACHE[key] = tkimg

            return tkimg

        im    = Image.open(path).convert("RGBA")
        if angle: im = im.rotate(angle, resample=Image.BICUBIC, expand=True)

        im              = _center_fit_rgba(im, size)
        tkimg           = ImageTk.PhotoImage(im)
        ICON_CACHE[key] = tkimg

        return tkimg
    # --------------
    for frame in [fr_wdir, fr_wthr]:
        if not hasattr(frame, "_img_refs"): frame._img_refs = []

        for w in frame.winfo_children(): w.destroy()

    data = rows[0] if rows[0] else []
    wdir = int(data["wdir"]) if data["wdir"] else None
    wthr = str(data.get("wthr", "") or "")
    wmap = {   "晴": "extracted_sunny_45.png",
             "曇り": "extracted_cloudy_45.png",
               "雨": "extracted_rain_45.png",
               "雪": "extracted_snow_45.png",   }
    # ------------- 天気 ---------------
    icon_path = os.path.join(WEATHER_DIR, wmap[wthr]) if wthr in wmap else None

    if icon_path:
        tkimg = _photo_cached(icon_path, angle=None, size=(42, 42))
        fr_wthr._img_refs.append(tkimg)
        tk.Label(fr_wthr, image=tkimg, bg=HDR_COLOR).place(x=7, y=-2)
    else:
        tk.Label(fr_wthr, text="", bg=HDR_COLOR).place(x=7, y=-2)

    # -------------- 風向 --------------
    arrow_path = os.path.join(WEATHER_DIR, "extracted_arrow_45.png")

    if  wdir and 1 <= wdir <= 16:
        step  = (wdir -1) %16
        angle = -22.5 *step
        tkimg = _photo_cached(arrow_path, angle=angle, size=(45,45))
        fr_wdir._img_refs.append(tkimg)
        tk.Label(fr_wdir, image=tkimg, bg=HDR_COLOR).grid(sticky="nsew" )
    else:
        tk.Label(fr_wdir, text="", bg=HDR_COLOR).grid(sticky="nsew")

# ============================= 選手画像更新 ===================================
def set_player_image(label:tk.Label, player_id:int, size:tuple):

    w, h = size[0], size[1]
    key  = (player_id, w, h)

    if not key in PLAYER_IMG_CACHE:
        p = PLAYER_IMG_DIR / f"{int(player_id)}.jpg"
        if not p.exists(): return

        try:
            im     = Image.open(p).convert("RGB")
            iw, ih = im.size
            if iw <= 0 or ih <= 0: return
    
            scale = min(w / iw, h / ih)
            new_w = max(1, int(iw * scale))
            new_h = max(1, int(ih * scale))
            im    = im.resize((new_w, new_h), Image.LANCZOS)
            img   = ImageTk.PhotoImage(im)
            PLAYER_IMG_CACHE[key] = img

        except Exception: return
    else:
        img = PLAYER_IMG_CACHE[key]

    label.configure(image=img, text="")
    label._player_photo_ref = img

# ======================= 欠場ﾌﾚｰﾑ ﾏｽｸ処理 ===========================
def apply_absent_bg(frame:tk.Misc, gray:str="#cfcfcf"):

    #---------------
    def _walk(root):
        yield root
        for ch in getattr(root, "winfo_children", lambda:[])():
            yield from _walk(ch)
    #---------------
    for w in _walk(frame):
        try:
            w.configure(background=gray)
            w.configure(fill=gray)
        except Exception: pass

# ====================================================================
def reset_absent_bg(self):

    for lane in range(1, 7):
        wdg = self.widgets_main[lane]["absent_fr"]
        #-----------
        def _walk(root):
            yield root
            for ch in getattr(root, "winfo_children", lambda:[])():
                yield from _walk(ch)
        #-----------
        for w in _walk(wdg):
            try: 
                w.configure(background="white")
                w.configure(fill="white")
            except Exception: pass

# ============================ 開催種アイコン表示 ==============================
def framing_held_type_icon(self, lbl:tk.Label, h_type:int):

    if not h_type:
        lbl.configure(image="", text="")
        setattr(lbl, "_held_img", None)
        return

    base_map = {1: "morning", 2: "summertime", 3: "nighter", 4: "midnight"}
    base     = base_map.get(h_type)
    path     = os.path.join(H_TYPE_ICON_DIR, f"{base}.png")
    img      = tk.PhotoImage(file=path)
    lbl.configure(image=img)
    setattr(lbl, "_held_img", img)

# ==============================================================================
