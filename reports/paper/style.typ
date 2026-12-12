#import "palette.typ": ink, blue, rule
#import "data.typ": data
#let muted = rgb("526174")
#let sans(size,body,weight:600,fill:ink) = text(font:"Inter",size:size,weight:weight,fill:fill,body)
#let paper(doc) = {
  set document(title:"QuantBench. Влияние квантования на потребление видеопамяти и перплексию Qwen2.5-1.5B", date:none)
  set page(paper:"a4",margin:(x:24mm,y:23mm),header-ascent:8mm,footer-descent:8mm,
    header:context {
      if counter(page).get().first()>1 {
        sans(8.5pt,fill:muted,[QuantBench #h(1fr) #text(weight:400)[Квантование Qwen2.5-1.5B]])
        v(4pt)
        line(length:100%,stroke:.5pt+rule)
      }
    },
    footer:context {
      line(length:100%,stroke:.5pt+rule)
      v(4pt)
      sans(8.5pt,fill:muted,weight:400,[QuantBench #h(1fr) #counter(page).display("1 / 1",both:true)])
    })
  set text(font:"STIX Two Text",lang:"ru",size:11pt,fill:ink,top-edge:"cap-height",bottom-edge:"baseline",hyphenate:true)
  set par(justify:true,leading:6.773pt,spacing:11.773pt)
  show math.equation: set text(font:"STIX Two Math")
  show math.equation.where(block:true): set math.equation(numbering:"(1)")
  show raw: set text(font:"JetBrains Mono",size:8.7pt)
  show link: set text(fill:blue)
  set heading(numbering:"1.1")
  show heading: it => {
    let sub=it.level==2
    block(sticky:true,above:if sub {12pt} else {18pt},below:if sub {6pt} else {8pt})[
      #set par(justify:false)
      #sans(if sub {11.5pt} else {14pt},[
        #if it.numbering!=none {text(fill:blue,counter(heading).display()) ; h(5pt)}
        #it.body
      ])
    ]
  }
  show figure.caption: set text(size:9.5pt,fill:muted)
  show figure.caption: set par(leading:5.7pt,justify:false)
  show figure.where(kind:table): set figure.caption(position:top)
  set figure.caption(separator:[. ])
  set figure(gap:8pt)
  show figure: set block(above:12pt,below:12pt)
  doc
}
#let metrics(field,names) = {
  set text(font:"Inter",size:10pt,number-width:"tabular",hyphenate:false)
  table(columns:(1fr,80pt,80pt,80pt),inset:(x:4pt,y:5.2pt),stroke:none,align:(left,right,right,right),
    table.hline(stroke:.85pt+ink),
    table.header([Показатель],..data.enumerate().map(((i,d))=>[ #text(weight:600,d.mode) ])),
    table.hline(stroke:.5pt+rule),
    ..names.enumerate().map(((i,n))=>(n,..data.map(d=>d.at(field).at(i)))).flatten(),
    table.hline(stroke:.85pt+ink))
}
#let refs = json("references.json")
#let cite(..nums) = box(text(fill:blue)[\[#nums.pos().map(n=>link(label("src"+str(n)),str(n))).join([, ])\]])
#let sources() = {
  set text(size:9.5pt)
  set par(leading:5.7pt,justify:false)
  for (i,ref) in refs.enumerate() {
    [#block(above:10pt,breakable:false)[#grid(columns:(22pt,1fr),
      text(fill:blue,[\[#(i+1)\]]),[
        #for item in ref {
          if "url" in item {link(item.url,item.text)} else {item.text}
        }
      ])]
    #label("src"+str(i+1))]
  }
}


#let section-break() = pagebreak(weak:true)
#let term(body) = sans(10pt,body)
#let front(title,subtitle,summary,keywords) = [
#sans(10pt,fill:blue,[QUANTBENCH #h(1fr) #text(weight:400)[Научно-технический отчёт]])
#v(6pt)
#line(length:100%,stroke:0.5pt+rule)
#v(10pt)
#block[
  #set par(leading:10pt,justify:false)
  #sans(24pt,title)
]
#v(2pt)
#sans(12pt,weight:400,fill:muted,subtitle)
#v(4pt)
#block(width:100%,fill:rgb("f2f5f8"),inset:(x:13pt,y:12pt))[
  #set text(size:10.5pt)
  #set par(leading:6.25pt)
  #sans(10pt,fill:blue,[Аннотация]) #h(3pt) #summary
]
#text(size:9.5pt,fill:muted,keywords)
]
#let entry(name,body) = block(above:13pt)[#sans(10pt,fill:blue,name) #v(5pt) #body]
