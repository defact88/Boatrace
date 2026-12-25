# -*- coding: utf-8 -*-
# C:\boatrace\UI\Helpers\Custum_func.py

import tkinter as tk
import ctypes
from ctypes import wintypes
from tkinter import font as tkfont

GUI, MUI, HNH, CBR     = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK, BD = "groove", "solid", "ridge", "raised", "sunken", "bold"
ALL, CT                = "nsew", "center"
MAIN_BG  = "#F0F4FA"

FONT = ("Meiryo UI",11)
#---------------------------------------
def set_ime_font(widget, font_name="Meiryo UI", font_size=9):
    hwnd  = widget.winfo_id()
    imm32 = ctypes.windll.imm32
    himc  = imm32.ImmGetContext(hwnd)
    if not himc:
        return

    class LOGFONTW(ctypes.Structure):
        _fields_ = [
            ("lfHeight", wintypes.LONG),
            ("lfWidth", wintypes.LONG),
            ("lfEscapement", wintypes.LONG),
            ("lfOrientation", wintypes.LONG),
            ("lfWeight", wintypes.LONG),
            ("lfItalic", wintypes.BYTE),
            ("lfUnderline", wintypes.BYTE),
            ("lfStrikeOut", wintypes.BYTE),
            ("lfCharSet", wintypes.BYTE),
            ("lfOutPrecision", wintypes.BYTE),
            ("lfClipPrecision", wintypes.BYTE),
            ("lfQuality", wintypes.BYTE),
            ("lfPitchAndFamily", wintypes.BYTE),
            ("lfFaceName", wintypes.WCHAR * 32),
        ]

    hdc = ctypes.windll.user32.GetDC(hwnd)
    dpi_y = ctypes.windll.gdi32.GetDeviceCaps(hdc, 90)  # LOGPIXELSY = 90
    ctypes.windll.user32.ReleaseDC(hwnd, hdc)

    lf = LOGFONTW()
    lf.lfHeight = -int(font_size * dpi_y / 72)
    lf.lfWeight = 400  # FW_NORMAL
    lf.lfCharSet = 128  # SHIFTJIS_CHARSET
    lf.lfFaceName = font_name

    imm32.ImmSetCompositionFontW(himc, ctypes.byref(lf))
    imm32.ImmReleaseContext(hwnd, himc)

# カスタム短縮表記 Frame -----------------------------------
class cFr(tk.Frame):
    def __init__( self, master=None, *, W=None, H=None, Rel=None, Bd=None, bg=None,
                         HLbg=None, HLth=None, Csr=None, px=None, py=None, **kwargs ):

        if W    is not None: kwargs['width']               = W
        if H    is not None: kwargs['height']              = H
        if Rel  is not None: kwargs['relief']              = Rel
        if Bd   is not None: kwargs['bd']                  = Bd[0] ;kwargs['relief'] = Bd[1]
        if HLbg is not None: kwargs['highlightbackground'] = HLbg
        if HLth is not None: kwargs['highlightthickness']  = HLth
        if Csr  is not None: kwargs['cursor']              = Csr
        if px   is not None: kwargs['padx']                = px
        if py   is not None: kwargs['pady']                = py

        kwargs['background'] = bg if bg else MAIN_BG

        super().__init__(master, **kwargs)

    # ------------------------
    def Cconf(self, col, W=None, Wgt=None, Min=None, **kwargs):

        if W   is not None: kwargs['weight']  = W
        if Wgt is not None: kwargs['weight']  = Wgt
        if Min is not None: kwargs['minsize'] = Min

        self.grid_columnconfigure(col, **kwargs)

    # ------------------------
    def Rconf(self, row, W=None, Wgt=None, Min=None, **kwargs):

        if W   is not None: kwargs['weight']  = W
        if Wgt is not None: kwargs['weight']  = Wgt
        if Min is not None: kwargs['minsize'] = Min

        self.grid_rowconfigure(row, **kwargs)

    # ------------------------
    def _gConf(self, R=None, C=None):

        if R:
            for r, i in enumerate(R):
                self.grid_rowconfigure(r, minsize=i)
        if C:
            for c, i in enumerate(C):
                self.grid_columnconfigure(c, minsize=i)

    # ------------------------
    def _grid( self, R=None, C=None, Cspan=None, Rspan=None, Stk=None,
                                            px=None, py=None, **kwargs ):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        kwargs['sticky'] = ALL if Stk is None else None if Stk == "N" else Stk

        self.grid(**kwargs)
        self.grid_propagate(False)

    # ------------------------
    def Pgate(self):

        self.grid_propagate(False)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

    # ------------------------
    def _config( self, Anc=None, W=None, H=None, Bd=None, Rel=None,
                               Csr=None, px=None, py=None, **kwargs ):

        if W    is not None: kwargs['width']  = W
        if H    is not None: kwargs['height'] = H
        if Anc  is not None: kwargs['anchor'] = Anc
        if Bd   is not None: kwargs['bd']     = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel  is not None: kwargs['relief'] = Rel
        if Csr  is not None: kwargs['cursor'] = Cur
        if px   is not None: kwargs['padx']   = px
        if py   is not None: kwargs['pady']   = py

        self.configure(**kwargs)

# カスタム短縮表記 Text ------------------------------------
class cTxt(tk.Text):
    def __init__( self, master=None, *, W=None, H=None, Txt=None, Jst=None, Bd=None, Rel=None,
                  Wrap=None, Img=None, Csr=None, HLbg=None, HLth=None, px=None, py=None,
                  bg=None, YsrCmd=None, Sp1=2, Sp2=6, **kwargs ):

        if W      is not None: kwargs['width']               = W
        if H      is not None: kwargs['height']              = H
        if Bd     is not None: kwargs['bd']                  = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel    is not None: kwargs['relief']              = Rel
        if Csr    is not None: kwargs['cursor']              = Csr
        if HLbg   is not None: kwargs['highlightbackground'] = HLbg
        if HLth   is not None: kwargs['highlightthickness']  = HLth
        if px     is not None: kwargs['padx']                = px
        if py     is not None: kwargs['pady']                = py
        if YsrCmd is not None: kwargs['yscrollcommand']      = YsrCmd

        kwargs['spacing1']   = Sp1
        kwargs['spacing2']   = Sp2
        kwargs['background'] = bg if bg else (master["bg"] if master else MAIN_BG)
        kwargs['wrap']       = Wrap if Wrap else tk.WORD

        super().__init__(master, **kwargs)

        if Jst is not None:
            self.tag_config("custom_alignment", justify=Jst)
        if Img is not None:
            self.image_create(tk.END, image=Img)
        if Txt is not None:
            tag = "custom_alignment" if Jst is not None else ""
            self.insert(tk.END, Txt, tag)

    # ------------------------
    def Cconf(self, col, W=None, Wgt=None, Min=None, **kwargs):

        if W   is not None: kwargs['weight']  = W
        if Wgt is not None: kwargs['weight']  = Wgt
        if Min is not None: kwargs['minsize'] = Min

        self.grid_columnconfigure(col, **kwargs)

    # ------------------------
    def Rconf(self, row, W=None, Wgt=None, Min=None, **kwargs):

        if W   is not None: kwargs['weight']  = W
        if Wgt is not None: kwargs['weight']  = Wgt
        if Min is not None: kwargs['minsize'] = Min

        self.grid_rowconfigure(row, **kwargs)

    # ------------------------
    def _grid(self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None, **kwargs):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        kwargs['sticky'] = ALL if Stk is None else None if Stk == "N" else Stk

        self.grid(**kwargs)
        self.grid_propagate(False)

    # ------------------------
    def Pgate(self):

        self.grid_propagate(False)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)
    # ------------------------
    def _focus_set(self, root):

        self.bind("<FocusIn>", lambda e:set_ime_font(self, FONT[0], FONT[1]))
        root.after(100, lambda: set_ime_font(self, FONT[0], FONT[1]))

        self.focus_set()
    # ------------------------
    def _config( self, W=None, H=None, Bd=None, Rel=None, Jst=None, Wrap=tk.WORD, Txt=None,
                 Img=None, Csr=None, HLbg=None, HLth=None, px=None, py=None, YsrCmd=None, **kwargs ):

        if W      is not None: kwargs['width']               = W
        if H      is not None: kwargs['height']              = H
        if Bd     is not None: kwargs['bd']                  = Bd
        if Rel    is not None: kwargs['relief']              = Rel
        if Csr    is not None: kwargs['cursor']              = Csr
        if HLbg   is not None: kwargs['highlightbackground'] = HLbg
        if HLth   is not None: kwargs['highlightthickness']  = HLth
        if px     is not None: kwargs['padx']                = px
        if py     is not None: kwargs['pady']                = py
        if Wrap   is not None: kwargs['wrap']                = Wrap 
        if YsrCmd is not None: kwargs['yscrollcommand']      = YsrCmd

        if (Txt is not None) or (Img is not None) or (Jst is not None):
            self.configure(state=tk.NORMAL)
            if (Txt is not None) or (Img is not None):
                self.delete("1.0", tk.END)
            tag = ""
            if Jst is not None:
                self.tag_config("custom_alignment", justify=Jst)
                tag = "custom_alignment"
            if Img is not None:
                self.image_create(tk.END, image=Img)
            if Txt is not None:
                self.insert(tk.END, Txt, tag)

            #self.configure(state=tk.DISABLED)
        if kwargs:
            self.configure(**kwargs)

# カスタム短縮表記 Label -----------------------------------
class cLbl(tk.Label):
    def __init__( self, master=None, *, W=None, H=None, Anc=None, Jst=None, bg=None, Bd=None,
                  Rel=None, Wrap=None, Txtv=None, Img=None, Csr=None, HLbg=None, HLth=None,
                  px=None, py=None , **kwargs ):

        if W    is not None: kwargs['width']               = W
        if H    is not None: kwargs['height']              = H
        if Anc  is not None: kwargs['anchor']              = Anc
        if Jst  is not None: kwargs['justify']             = Jst
        if Bd   is not None: kwargs['bd']                  = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel  is not None: kwargs['relief']              = Rel
        if Wrap is not None: kwargs['wraplength']          = Wrap
        if Txtv is not None: kwargs['textvariable']        = Txtv
        if Img  is not None: kwargs['image']               = Img
        if Csr  is not None: kwargs['cursor']              = Csr
        if HLbg is not None: kwargs['highlightbackground'] = HLbg
        if HLth is not None: kwargs['highlightthickness']  = HLth
        #if px   is not None: kwargs['padx']                = px
        #if py   is not None: kwargs['pady']                = py

        kwargs['bg']   = bg if bg else (master["bg"] if master else MAIN_BG)
        kwargs['padx'] = px or 0
        kwargs['pady'] = py or 0

        super().__init__(master, **kwargs)

    # ------------------------
    def Cconf(self, col, W=None, Min=None, **kwargs):

        if W   is not None: kwargs['weight']  = W
        if Min is not None: kwargs['minsize'] = Min

        self.grid_columnconfigure(col, **kwargs)

    # ------------------------
    def Rconf(self, row, W=None, Min=None, **kwargs):

        if W   is not None: kwargs['weight']  = W
        if Min is not None: kwargs['minsize'] = Min

        self.grid_rowconfigure(row, **kwargs)

    # ------------------------
    def _grid(self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None, **kwargs):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if Stk   is not None: kwargs['sticky']     = Stk
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        kwargs['sticky'] = ALL if Stk is None else Stk if Stk != "N" else None

        self.grid(**kwargs)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

    # ------------------------
    def _config( self, Anc=None, W=None, H=None, Bd=None, Rel=None, Jst=None, Wrap=None,
                 Txtv=None, Img=None, Csr=None, HLbg=None, HLth=None, px=None, py=None, **kwargs ):

        if W    is not None: kwargs['width']               = W
        if H    is not None: kwargs['height']              = H
        if Anc  is not None: kwargs['anchor']              = Anc
        if Bd   is not None: kwargs['bd']                  = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel  is not None: kwargs['relief']              = Rel
        if Jst  is not None: kwargs['justify']             = Jst
        if Wrap is not None: kwargs['wraplength']          = Wrap
        if Txtv is not None: kwargs['textvariable']        = Txtv
        if Img  is not None: kwargs['image']               = Img
        if Csr  is not None: kwargs['cursor']              = Csr
        if HLbg is not None: kwargs['highlightbackground'] = HLbg
        if HLth is not None: kwargs['highlightthickness']  = HLth
        if px   is not None: kwargs['padx']                = px
        if py   is not None: kwargs['pady']                = py
        if Wrap is not None: kwargs['wraplength']          = Wrap

        self.configure(**kwargs)
    # ------------------------
    def _cBind(self, *pargs):

        self.bind(*pargs)
        if pargs[0] == "<Button-1>":
            self.config(cursor="hand2")

# カスタム短縮表記 Button ----------------------------------
class cBtn(tk.Button):
    def __init__( self, master=None, *, W=None, H=None, Anc=None, Jst=None, Bd=None, Rel=None,
                 font=None, Img=None, Com=None, Cmd=None, Csr=None,  px=None, py=None, **kwargs ):

        if W   is not None: kwargs['width']      = W
        if H   is not None: kwargs['height']     = H
        if Anc is not None: kwargs['anchor']     = Anc
        if Jst is not None: kwargs['justify']    = Jst
        if Bd  is not None: kwargs['bd']         = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel is not None: kwargs['relief']     = Rel
        if Img is not None: kwargs['image']      = Img
        if Com is not None: kwargs['command']    = Com
        if Cmd is not None: kwargs['command']    = Cmd
        if px  is not None: kwargs['padx']       = px
        if py  is not None: kwargs['pady']       = py

        kwargs['cursor'] = "hand2" if Csr  is None else Csr
        kwargs['font']   = (MUI,8) if font is None else font

        super().__init__(master, **kwargs)

    # ------------------------
    def _grid( self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None,
                                                            ipx=None, ipy=None, **kwargs ):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py
        if ipx   is not None: kwargs['ipadx']      = ipx
        if ipy   is not None: kwargs['ipady']      = ipy

        kwargs['sticky'] = ALL if Stk is None else None if Stk == "N" else Stk

        self.grid(**kwargs)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

    # ------------------------
    def _config(self, Anc=None, W=None, H=None, Bd=None, Rel=None, Jst=None, Wrap=None,
                      Img=None, Com=None, Cmd=None, Csr=None, HLbg=None, HLth=None,
                      px=None, py=None, **kwargs ):

        if W    is not None: kwargs['width']               = W
        if H    is not None: kwargs['height']              = H
        if Anc  is not None: kwargs['anchor']              = Anc
        if Bd   is not None: kwargs['bd']                  = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel  is not None: kwargs['relief']              = Rel
        if Jst  is not None: kwargs['justify']             = Jst
        if Wrap is not None: kwargs['wraplength']          = Wrap
        if Img  is not None: kwargs['image']               = Img
        if Com  is not None: kwargs['command']             = Com
        if Cmd  is not None: kwargs['command']             = Cmd
        if Csr  is not None: kwargs['cursor']              = Csr
        if HLbg is not None: kwargs['highlightbackground'] = HLbg
        if HLth is not None: kwargs['highlightthickness']  = HLth
        if px   is not None: kwargs['padx']                = px
        if py   is not None: kwargs['pady']                = py

        self.configure(**kwargs)

# カスタム短縮表記 キャンバス ------------------------------
class cCvs(tk.Canvas):
    def __init__( self, master=None, *, W=None, H=None, Rel=None, Bd=None, bg=None,
                    HLth=None, HLbg=None, Scrgn=None, XsrCmd=None, YsrCmd=None, **kwargs ):

        if W       is not None: kwargs['width']               = W
        if H       is not None: kwargs['height']              = H
        if Rel     is not None: kwargs['relief']              = Rel
        if Bd      is not None: kwargs['borderwidth']         = Bd[0] ;kwargs['relief'] = Bd[1]
        if bg      is not None: kwargs['background']          = bg
        if HLth    is not None: kwargs['highlightthickness']  = HLth
        if HLbg    is not None: kwargs['highlightbackground'] = Hlbg
        if Scrgn   is not None: kwargs['scrollregion']        = Scrgn
        if XsrCmd  is not None: kwargs['xscrollcommand']      = XsrCmd
        if YsrCmd  is not None: kwargs['yscrollcommand']      = YsrCmd

        super().__init__(master, **kwargs)

    # ------------------------
    def _crtxt(self, x, y, *, W=None, Anc=None, Jst=None, **kwargs):

        if W   is not None: kwargs['width']   = W
        if Anc is not None: kwargs['anchor']  = Anc
        if Jst is not None: kwargs['justify'] = Jst

        self.create_text(x, y, **kwargs)

    # ------------------------
    def _crRct(self, x1, y1, x2, y2, *, W=None, outL=None, **kwargs):

        if W    is not None: kwargs['width']    = W
        if outL is not None: kwargs['outline']  = outL

        self.create_rectangle(x1, y1, x2, y2, **kwargs)

    # ------------------------
    def _itmconf( self, master=None, *, W=None, H=None, Rel=None, Bd=None, bg=None,
                                         HLth=None, HLbg=None, **kwargs ):

        if W    is not None: kwargs['width']               = W
        if H    is not None: kwargs['height']              = H
        if Rel  is not None: kwargs['relief']              = Rel
        if Bd   is not None: kwargs['borderwidth']         = Bd[0] ;kwargs['relief'] = Bd[1]
        if bg   is not None: kwargs['background']          = bg
        if HLth is not None: kwargs['highlightthickness']  = HLth
        if HLbg is not None: kwargs['highlightbackground'] = Hlbg

        self.itemconfigure(**kwargs)

    # ------------------------
    def _grid(self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None, **kwargs):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if Stk   is not None: kwargs['sticky']     = Stk
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        self.grid(**kwargs)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

    # ------------------------
    def _config(self, W=None, H=None, Bd=None, Rel=None, Csr=None, HLth=None, HLbg=None,
                      SrRgn=None, XsrCmd=None, YsrCmd=None, **kwargs ):

        if W       is not None: kwargs['width']               = W
        if H       is not None: kwargs['height']              = H
        if Bd      is not None: kwargs['bd']                  = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel     is not None: kwargs['relief']              = Rel
        if Csr     is not None: kwargs['cursor']              = Csr
        if HLth    is not None: kwargs['highlightthickness']  = Hlth
        if HLbg    is not None: kwargs['highlightbackground'] = Hlbg
        if SrRgn   is not None: kwargs['scrollregion']        = SrRgn
        if XsrCmd  is not None: kwargs['xscrollcommand']      = XsrCmd
        if YsrCmd  is not None: kwargs['yscrollcommand']      = YsrCmd

        self.configure(**kwargs)

# カスタム短縮表記 テキストボックス ------------------------
class cEnt(tk.Entry):
    def __init__( self, master=None, *, W=None, H=None, Insbg=None, Com=None, Bd=None,
                                               Rel=None, Jst=None, Txtv=None, **kwargs ):
        if W     is not None: kwargs['width']            = W
        if H     is not None: kwargs['height']           = H
        if Insbg is not None: kwargs['insertbackground'] = Insbg
        if Com   is not None: kwargs['command']          = Com
        if Bd    is not None: kwargs['bd']               = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel   is not None: kwargs['relief']           = Rel
        if Jst   is not None: kwargs['justify']          = Jst
        if Txtv  is not None: kwargs['textvariable']     = Txtv

        super().__init__(master, **kwargs)

    # ------------------------
    def _grid(self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None, **kwargs):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        kwargs['sticky'] = ALL if Stk is None else None if Stk == "N" else Stk

        self.grid(**kwargs)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

# カスタム短縮表記 スクロールバー --------------------------
class cSrb(tk.Scrollbar):
    def __init__(self, master=None, *, Com=None, Cmd=None, **kwargs):

        if Com is not None: kwargs['command'] = Com
        if Cmd is not None: kwargs['command'] = Cmd

        super().__init__(master, **kwargs)

    # ------------------------
    def _grid(self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None, **kwargs):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if Stk   is not None: kwargs['sticky']     = Stk
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        self.grid(**kwargs)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

    def _config(self, Com=None, Cmd=None, **kwargs):

        if Cmd is not None: kwargs['command'] = Cmd

        self.configure(**kwargs)

# カスタム短縮表記 SpinBox ---------------------------------
class cSpbx(tk.Spinbox):
    def __init__( self, master=None, *, W=None, H=None, disbg=None, disfg=None, Frm=None,
                                        To=None, Inc=None, Val=None, Rel=None, Bd=None,
                                        Txtv=None, Jst=None, px=None, py=None, **kwargs ):

        if W     is not None: kwargs['width']              = W
        if H     is not None: kwargs['height']             = H
        if disbg is not None: kwargs['disabledbackground'] = disbg
        if disfg is not None: kwargs['disabledforeground'] = disfg
        if Frm   is not None: kwargs['from_']              = Frm
        if To    is not None: kwargs['to']                 = To
        if Inc   is not None: kwargs['increment']          = Inc
        if Val   is not None: kwargs['values']             = Val
        if Bd    is not None: kwargs['bd']                 = Bd[0] ;kwargs['relief'] = Bd[1]
        if Rel   is not None: kwargs['relief']             = Rel
        if Txtv  is not None: kwargs['textvariable']       = Txtv
        if px    is not None: kwargs['padx']               = px
        if py    is not None: kwargs['pady']               = py

        kwargs['justify'] = Jst if Jst else "right"

        super().__init__(master, **kwargs)

    # ------------------------
    def _grid(self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None, **kwargs):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        kwargs['sticky'] = ALL if Stk is None else None if Stk == "N" else Stk

        self.grid(**kwargs)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

# カスタム短縮表記 Checkbutton ---------------------------------
class cCkbt(tk.Checkbutton):
    def __init__( self, master=None, *, W=None, H=None, Var=None, onV=None, offV=None,
                  txtV=None, Actbg=None, Actfg=None, Disfg=None, Rel=None, Bd=None,
                  Wrap=None, Anc=None, Jst=None, px=None, py=None, **kwargs ):

        if W     is not None: kwargs['width']              = W
        if H     is not None: kwargs['height']             = H
        if Var   is not None: kwargs['variable']           = Var
        if onV   is not None: kwargs['onvalue']            = onV
        if offV  is not None: kwargs['offvalue']           = offV
        if txtV  is not None: kwargs['textvariable']       = txtV
        if Actbg is not None: kwargs['activebackground']   = Actbg
        if Actfg is not None: kwargs['activeforeground']   = Actfg
        if Disfg is not None: kwargs['disabledforeground'] = Disfg
        if Rel   is not None: kwargs['relief']             = Rel
        if Bd    is not None: kwargs['bd']                 = Bd[0] ;kwargs['relief'] = Bd[1]
        if Wrap  is not None: kwargs['wraplength']         = Wrap
        if Anc   is not None: kwargs['anchor']             = Anc
        if Jst   is not None: kwargs['justify']            = Jst
        if px    is not None: kwargs['padx']               = px
        if py    is not None: kwargs['pady']               = py

        super().__init__(master, **kwargs)

    # ------------------------
    def _grid(self, R=None, C=None, Cspan=None, Rspan=None, Stk=None, px=None, py=None, **kwargs):

        if R     is not None: kwargs['row']        = R
        if C     is not None: kwargs['column']     = C
        if Cspan is not None: kwargs['columnspan'] = Cspan
        if Rspan is not None: kwargs['rowspan']    = Rspan
        if px    is not None: kwargs['padx']       = px
        if py    is not None: kwargs['pady']       = py

        kwargs['sticky'] = ALL if Stk is None else None if Stk == "N" else Stk

        self.grid(**kwargs)

    # ------------------------
    def _pack(self, Anc=None, Exp=None, px=None, py=None, **kwargs):

        if Exp is not None: kwargs['expand'] = Exp
        if Anc is not None: kwargs['anchor'] = Anc
        if px  is not None: kwargs['padx']   = px
        if py  is not None: kwargs['pady']   = py

        self.pack(**kwargs)

