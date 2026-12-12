#let data = json("metrics.json")
#let ink = rgb("181b20")
#let blue = rgb("245b91")
#let rule = rgb("d1d5db")
#let colors = (rgb("94a3b8"),rgb("3973ac"),rgb("238b82"))
#let mark(i) = if i == 0 {circle(radius: 3.6pt,fill: colors.at(i),stroke: .45pt+ink)} else {
  let m = square(size: 6.7pt, fill: colors.at(i),stroke: .45pt+ink)
  if i == 1 {m} else {rotate(45deg,m)}
}
#let chart() = block(width:162mm,height:344pt,clip:false)[
  #set text(font:"Inter",size:9pt,fill:ink,number-width:"tabular")
  #let put(x,y,body,anchor:left) = context {let s = measure(body); place(top+left,dx:x*1pt - s.width * (if anchor == right {1} else if anchor == center {0.5} else {0}),dy:y*1pt - s.height/2,body)}
  #let lab(x,y,t,a:left,b:false) = put(x,y,box(text(weight:if b {600} else {400},t)),anchor:a)
  #let bar(x,y,w,h,c,edge:none) = place(top+left,dx:x*1pt,dy:y*1pt,rect(width:w*1pt,height:h*1pt,fill:c,stroke:edge))
  #let axis(x,y,w) = bar(x,y,w,0.65,ink)
  #let title(x,y,id,name) = {
    put(x,y,text(10.5pt,weight:600,fill:blue,id))
    put(x+17,y,box(text(10.5pt,weight:600,name)))
  }
  #title(0,7,"A","Память на GPU, МиБ")
  #bar(262,3,11,8,white,edge:.8pt+ink)
  #lab(278,7,"После загрузки")
  #bar(379,3,11,8,ink)
  #lab(395,7,"Пик")
  #for j in range(5) {
    let y = 147 - j*30
    lab(31,y,("0","1 000","2 000","3 000","4 000").at(j),a:right)
    bar(38,y,418,.5,rule)
  }
  #for (i,d) in data.enumerate() {
    let x = 108+i*139
    for (k,v) in (d.load,d.peak).enumerate() {
      let h = v*.03
      let pos = x - 23 + 46*k
      let c = colors.at(i)
      bar(pos - 20,147 - h,40,h,if k==0 {c.lighten(76%)} else {c},edge: .7pt+c.darken(20%))
      lab(pos,140 - h,str(calc.round(v)),a:center)
    }
    put(x - 23,160,mark(i))
    lab(x - 12,160,d.mode,b:true)
  }
  #axis(38,147,418)
  #bar(0,176,459,.5,rule)
  #title(0,192,"B","Рост PPL относительно FP16, %")
  #title(241,192,"C","Пик памяти и PPL")
  #lab(242,203,"PPL")
  #for j in range(5) {
    let y=310 - j*24
    lab(14,y,str(2*j),a:right)
    bar(21,y,196,.5,rule)
    lab(265,y,("9,8","10,0","10,2","10,4","10,6").at(j),a:right)
    bar(271,y,185,.5,rule)
  }
  #axis(21,310,196)
  #axis(271,310,185)
  #for (i,d) in data.enumerate() {
    let x=54+65*i
    let y=310 - d.delta*12
    if i>0 {bar(x - 1,y,2,310 - y,colors.at(i))}
    put(x,y,mark(i),anchor:center)
    lab(x,y - 12,d.signed,a:center,b:true)
    lab(x,324,d.mode,a:center)
    let u=271+(d.peak - 1600)*185/2400
    let v=310 - (d.ppl - 9.8)*120
    put(u,v,mark(i),anchor:center)
    lab(u+if i==0 {-6} else {10},v - 5,d.mode,a:if i==0 {right} else {left},b:true)
  }
  #for (i,t) in ("1 600","2 400","3 200","4 000").enumerate() {
    let x=271+i*185/3
    bar(x,310,.6,3,ink)
    lab(x,320,t,a:if i==3 {right} else {center})
  }
  #lab(364,337,"Пик, МиБ",a:center)
]
