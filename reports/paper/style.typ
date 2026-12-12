// Local Russian adaptation of Arkheion 0.1.2 by Manuel Goulão.
// See arkheion-LICENSE.txt and docs/publication-design.md.
#import "palette.typ": ink, rule
#import "data.typ": data
#let paper(doc) = {
  set document(title:"QuantBench. Влияние квантования на потребление видеопамяти и перплексию Qwen2.5-1.5B", date:none)
  set page(paper:"a4",margin:(left:28mm,right:28mm,top:25mm,bottom:30mm),numbering:"1",number-align:center)
  set text(font:"Source Serif 4",lang:"ru",size:11.5pt,fill:ink,hyphenate:true,top-edge:"cap-height",bottom-edge:"baseline")
  set par(justify:true,linebreaks:"optimized",leading:7.7pt,spacing:13.7pt,
    justification-limits:(spacing:(min:85%,max:125%),tracking:(min:-0.01em,max:0.01em)))
  show math.equation: set text(font:"STIX Two Math",weight:400)
  show math.equation.where(block:true): set math.equation(numbering:"(1)")
  show math.equation.where(block:true): set block(above:10pt,below:10pt)
  show raw: set text(font:"Source Code Pro",size:10pt,hyphenate:false)
  set heading(numbering:"1.1")
  show heading: it => {
    let sub = it.level == 2
    block(sticky:true,above:if sub {16pt} else {22pt},below:if sub {8pt} else {10pt})[
      #set par(justify:false)
      #text(size:if sub {12pt} else {14pt},weight:600)[
        #if it.numbering != none {counter(heading).display(); h(.45em)}
        #it.body
      ]
    ]
  }
  show figure.caption: it => block(width:100%)[
    #set align(left)
    #set text(size:10pt)
    #set par(justify:false,leading:5pt)
    #strong[#it.supplement #context it.counter.display(it.numbering).] #it.body
  ]
  show figure.where(kind:table): set figure.caption(position:top)
  set figure(gap:8pt)
  show figure: set block(above:12pt,below:12pt)
  doc
}
#let metrics(field,names) = {
  set text(font:"Source Serif 4",size:10.5pt,number-width:"tabular",hyphenate:false)
  table(columns:(1fr,80pt,80pt,80pt),inset:(x:4pt,y:5.2pt),stroke:none,align:(left,right,right,right),
    table.hline(stroke:.85pt+ink),
    table.header([Показатель],..data.enumerate().map(((i,d))=>[ #text(weight:600,d.mode) ])),
    table.hline(stroke:.5pt+rule),
    ..names.enumerate().map(((i,n))=>(n,..data.map(d=>d.at(field).at(i)))).flatten(),
    table.hline(stroke:.85pt+ink))
}
#let refs = json("references.json")
#let cite(..nums) = box(text(fill:ink)[\[#nums.pos().map(n=>link(label("src"+str(n)),str(n))).join([, ])\]])
#let sources() = {
  set text(size:10.5pt)
  set par(leading:6pt,justify:false)
  for (i,ref) in refs.enumerate() {
    [#block(above:6pt,breakable:false)[#grid(columns:(22pt,1fr),
      text(fill:ink,[\[#(i+1)\]]),[
        #for item in ref {
          if "url" in item {link(item.url,item.text)} else {item.text}
        }
      ])]
    #label("src"+str(i+1))]
  }
}



// Arkheion 0.1.2 title rules, centered title and inset abstract,
// adapted to the existing QuantBench frontmatter interface.
#let section-break() = none
#let term(body) = text(weight:600,body)
#let front(title,subtitle,summary,keywords) = [
  #line(length:100%,stroke:2pt+ink)
  #pad(top:4pt,bottom:4pt,align(center)[
    #set par(justify:false)
    #block(text(weight:600,size:21pt,hyphenate:false,title))
  ])
  #line(length:100%,stroke:2pt+ink)
  #v(8pt)
  #align(center,text(size:11.5pt,hyphenate:false,subtitle))
  #pad(x:1.6em,top:1em,bottom:.4em)[
    #align(center,text(weight:600,size:11.5pt)[Аннотация])
    #v(6pt)
    #set text(size:11pt)
    #set par(justify:true,linebreaks:"optimized",leading:7pt)
    #summary
  ]
  #align(left)[
    #set par(justify:false)
    #text(size:10.5pt,keywords)
  ]
]
#let entry(name,body) = block(above:12pt)[
  #block(sticky:true,below:4pt,text(weight:600,name))
  #body
]
