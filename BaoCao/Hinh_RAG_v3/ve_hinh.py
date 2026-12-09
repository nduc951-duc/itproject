"""Vẽ ba hình của bản v3. Chạy bằng Python có Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math

OUT = Path(__file__).resolve().parent
INK, BLUE, ORANGE, GRAY = "#183748", "#d9ebf4", "#fae3cc", "#e6ecee"
S = 2

def font(size, bold=False):
    for name in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size*S)
        except OSError:
            pass
    raise RuntimeError("Cần Arial hoặc DejaVu Sans")

class Figure:
    def __init__(self, height):
        self.im = Image.new("RGB", (1200*S,height*S), "white")
        self.g = ImageDraw.Draw(self.im)
    def text(self,x,y,s,size=27,bold=False,color=INK,anchor="mm"):
        self.g.text((x*S,y*S),s,font=font(size,bold),fill=color,anchor=anchor)
    def box(self,x,y,w,h,fill):
        self.g.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),radius=12*S,fill=fill)
    def arrow(self,x,y,X,Y):
        a=math.atan2(Y-y,X-x)
        self.g.line((x*S,y*S,X*S,Y*S),fill=INK,width=3*S)
        self.g.polygon([(X*S,Y*S)]+[((X-13*math.cos(a+t))*S,(Y-13*math.sin(a+t))*S) for t in (-.48,.48)],fill=INK)
    def save(self,n):
        self.im.save(OUT/f"Hinh_2_{n}.png",dpi=(400,400))

def system():
    f=Figure(555)
    f.text(15,22,"Chuẩn bị tài liệu",28,True,anchor="lm")
    def step(x,y,n,name,ref,fill):
        f.box(x,y,264,99,fill)
        f.g.ellipse(((x+10)*S,(y+13)*S,(x+44)*S,(y+47)*S),fill=INK)
        f.text(x+27,y+30,str(n),24,True,"white")
        f.text(x+154,y+32,name,20 if n == 4 else 23,True)
        f.text(x+132,y+73,"Mục "+ref,24)
    step(10,88,1,"Tiếp nhận nguồn","2.2",GRAY)
    step(467,88,2,"Chia đoạn","2.3",GRAY)
    step(925,88,3,"Lập chỉ mục","2.4",BLUE)
    for x,title in [(276,"Khối có vị trí"),(733,"Đoạn đủ ngắn")]:
        f.text(x+94,109,title,24);f.arrow(x,143,x+187,143)
    f.arrow(1056,190,1056,325);f.text(1036,251,"Bản ghi chỉ mục",24,anchor="rm")
    f.text(15,278,"Mỗi khi khách hỏi",28,True,anchor="lm")
    step(925,330,4,"Xếp hạng, lấy nguồn","2.5",BLUE)
    step(467,330,5,"Ghép nguồn, sinh","2.6",ORANGE)
    step(10,330,6,"Kiểm tra căn cứ","2.7",GRAY)
    f.text(827,346,"Đoạn đã xếp hạng",22);f.arrow(922,382,734,382)
    f.text(369,345,"Đáp án + trích dẫn",21);f.arrow(464,382,277,382)
    f.text(1057,465,"Câu hỏi của khách",24);f.arrow(1057,450,1057,430)
    f.text(598,465,"Ngữ cảnh [S1], [S2]",24)
    f.text(598,502,"Qwen sinh câu trả lời",24)
    f.save(1)

def overlap():
    f=Figure(395)
    f.text(14,24,"Hai cửa sổ đầu • giới hạn 256 token",29,True,anchor="lm")
    def bar(y,a,b,color):
        x=lambda k:345+k*.405
        f.g.rectangle((x(a)*S,y*S,x(b)*S,(y+44)*S),fill=color)
    for y,label,a,b in [(84,"0 token lặp",976,2003),(235,"38 token chồng lấn",838,1843)]:
        f.text(12,y+26,label,27,True,anchor="lm")
        bar(y,2,975,"#417388");bar(y+49,a,b,"#a45f34")
        if a==838:
            for yy in (y,y+49):bar(yy,838,975,"#743f82")
        f.text(494,y+23,"[2, 975)",26,True,"white")
        f.text(345+.405*(a+b)/2,y+72,f"[{a}, {b})",26,True,"white")
    f.box(348,346,33,28,"#743f82");f.text(397,360,"vùng lặp  [838, 975)",26,anchor="lm")
    f.save(2)

def ranking():
    f=Figure(395)
    f.text(15,25,"Q09 • Hai đoạn chính sách",30,True,anchor="lm")
    for x,name,s1,s2 in [(12,"BM25","10,144","3,714"),(415,"Cosine","0,596","0,557"),(818,"RRF","2/61","2/62")]:
        f.box(x,70,368,141,BLUE);f.text(x+18,98,name,29,True,anchor="lm")
        f.text(x+18,145,"Đoạn phí     "+s1,26,anchor="lm");f.text(x+18,185,"Đoạn còn lại     "+s2,26,anchor="lm")
    f.text(15,251,"RRF = 1/(60 + hạng) từ mỗi danh sách, rồi cộng;",28,anchor="lm")
    f.text(15,294,"đoạn đứng đầu ở cả hai: 1/61 + 1/61 ≈ 0,03279",28,anchor="lm")
    f.text(15,356,"Chỉ có hai đoạn nên hình minh họa cách tính, chưa phân biệt được các phương pháp.",26,anchor="lm")
    f.save(4)

if __name__ == "__main__":
    system()
    overlap()
    ranking()

