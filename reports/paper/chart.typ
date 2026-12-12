#import "palette.typ": *
#import "data.typ": data
#let colors = (rgb("94a3b8"),rgb("3973ac"),rgb("238b82"))
#let mark(i) = if i == 0 {circle(radius: 3.6pt,fill: colors.at(i),stroke: .45pt+ink)} else {
  let m = square(size: 6.7pt, fill: colors.at(i),stroke: .45pt+ink)
  if i == 1 {m} else {rotate(45deg,m)}
}
#let chart() = block(width:154mm,height:365pt,clip:false)[
  #set text(font:"Source Sans 3",size:10pt,fill:ink,number-width:"tabular")
  #let put(x,y,body,anchor:left) = context {let s = measure(body); place(top+left,dx:x*1pt - s.width * (if anchor == right {1} else if anchor == center {0.5} else {0}),dy:y*1pt - s.height/2,body)}
  #let lab(x,y,t,a:left,b:false) = put(x,y,box(text(weight:if b {600} else {400},t)),anchor:a)
  #let bar(x,y,w,h,c,edge:none) = place(top+left,dx:x*1pt,dy:y*1pt,rect(width:w*1pt,height:h*1pt,fill:c,stroke:edge))
  #let axis(x,y,w) = bar(x,y,w,0.65,ink)
  #let title(x,y,id,name) = {
    put(x,y,text(10.5pt,weight:600,fill:ink,id))
    put(x+17,y,box(text(10.5pt,weight:600,name)))
  }
  #title(0,7,"A","Потребление видеопамяти, МиБ")
  #bar(262,22,10,8,white,edge:.8pt+ink)
  #lab(278,26,"После загрузки")
  #bar(375,22,10,8,ink)
  #lab(391,26,"Пик")
  #for j in range(5) {
    let y = 167 - j*30
    lab(31,y,("0","1 000","2 000","3 000","4 000").at(j),a:right)
    bar(38,y,395,.5,rule)
  }
  #for (i,d) in data.enumerate() {
    let x = 104+i*131
    for (k,v) in (d.load,d.peak).enumerate() {
      let h = v*.03
      let pos = x - 23 + 46*k
      let c = colors.at(i)
      bar(pos - 20,167 - h,40,h,if k==0 {c.lighten(76%)} else {c},edge: .7pt+c.darken(20%))
      lab(pos,160 - h,str(calc.round(v)),a:center)
    }
    put(x - 23,180,mark(i))
    lab(x - 12,180,d.mode,b:true)
  }
  #axis(38,167,395)
  #bar(0,196,436,.5,rule)
  #title(0,212,"B","Изменение PPL к FP16, %")
  #title(225,212,"C","Память и перплексия")
  #lab(227,225,"PPL")
  #for j in range(5) {
    let y=330 - j*24
    lab(14,y,str(2*j),a:right)
    bar(21,y,184,.5,rule)
    lab(247,y,("9,8","10,0","10,2","10,4","10,6").at(j),a:right)
    bar(253,y,180,.5,rule)
  }
  #axis(21,330,184)
  #axis(253,330,180)
  #for (i,d) in data.enumerate() {
    let x=49+65*i
    let y=330 - d.delta*12
    if i>0 {bar(x - 1,y,2,330 - y,colors.at(i))}
    put(x,y,mark(i),anchor:center)
    lab(x,y - 12,d.signed,a:center,b:true)
    lab(x,344,d.mode,a:center)
    let u=253+(d.peak - 1600)*180/2400
    let v=330 - (d.ppl - 9.8)*120
    put(u,v,mark(i),anchor:center)
    lab(u+if i==0 {-6} else {10},v - 5,d.mode,a:if i==0 {right} else {left},b:true)
  }
  #for (i,t) in ("1 600","2 400","3 200","4 000").enumerate() {
    let x=253+i*180/3
    bar(x,330,.6,3,ink)
    lab(x,340,t,a:if i==3 {right} else {center})
  }
  #lab(343,357,"Пиковая память, МиБ",a:center)
]
