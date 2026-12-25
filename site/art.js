// A small pixel illustration beside each guide. One canvas unit is one pixel.
function illustration(note) {
  const canvas = document.createElement('canvas')
  canvas.width = 82
  canvas.height = 58
  canvas.setAttribute('aria-hidden','true')
  const c = canvas.getContext('2d')
  const dev = note.category === 'dev'
  const ink = '#262840'
  const colors = {
    k:ink,w:'#fffdf0',f:'#ffd399',a:'#fba957',o:'#dc743b',r:'#e94e64',s:'#a04442',
    g:'#248569',l:'#7fd061',m:'#b6ec8d',t:'#56c897',y:'#ffe075',v:'#9860ce',b:'#5250a4',
    d:'#454a79',h:'#a5b8ec',u:'#708ada',e:'#e1edff',p:'#f585ab',x:'#784032',j:'#443040'
  }
  if(['map','playtest','balance'].includes(note.icon)) Object.assign(colors,{g:'#345898',l:'#66a7ee',m:'#abdbff',t:'#4e80d1'})
  function rect(x,y,w,h,color) {
    c.fillStyle=colors[color]||color
    c.fillRect(x,y,w,h)
  }
  function sprite(x,y,lines) {
    lines.forEach((line,i)=>[...line].forEach((key,j)=>{
      if(colors[key]) rect(x+j,y+i,1,1,key)
    }))
  }
  rect(8,51,64,2,'#dfe8fa')
  rect(15,53,51,1,'#ecf0ff')
  for(const [x,y] of [[6,31],[11,13],[48,6],[72,34],[58,28]]) {
    rect(x,y,1,5,'#f4b42f');rect(x-2,y+2,5,1,'#f4b42f')
  }
  const leaf=['....gg....','...gltg...','gg.gltg.gg','glggtggglg','.glgtgltg.','..gggggg..']
  sprite(3,45,leaf)
  sprite(69,45,leaf)
  if(dev){
    sprite(17,14,[
      '...........kkk','..........krrrk','..........krrrk','...........kkk','............k',
      '....kkkkkkkkkkkkkkkkkk','...khwwwwwwwwwwwwwwwhek','..khweeeeeeeeeeeeeeeehhk',
      '..kwekkkkkkkkkkkkkkkkehk','..kekddddddddddddddddkhk','kkkekddkkkddddddkkkddkhkkk',
      'kukekddktkddddddktkddkhkuk','kukekddkmkddddddkmkddkhkuk','kukekddkkkddddddkkkddkhkuk',
      'kukekddddddddddddddddkhkuk','kkkekdddddkddddkdddddkhkkk','..kekddddddkkkkddddddkhk',
      '..khekkkkkkkkkkkkkkkkehk','..khheeeeeeeeeeeeeeehhuk','...kukhhhhhhhhhhhhhhuuk',
      '....kkkkkkkkkkkkkkkkkk','.........kddddddk','......kkkkkkkkkkkkkk','....kkhhheeeeeeheeuhkk',
      '...khhekkwwwwwwwwkkhhuk','...kheukehhhhhhhhkuhhuuk','...kuukkhhhhhhhhhuukkuuk'])
  } else {
    sprite(16,9,[
      '...........kkkkkkkkk','........kkkmllllllllkk','.......kmlllllttttttttkk',
      '......kmllttttttggggttttk','.....kmlttttttgggggtttlttk','....kmlttttgggggttllllllttk',
      '...kmltttggggttlmmmmmmlllttk','...kltttgggtlmkkkkkkkkmmlltk','..kllttgggtlkkxooooooxkkmlltk',
      '..kltttggtlkxooaaaoooooxkmltk','..kltttggtkxoaaaxoooxoooxkltk','..kltttgtkxoaaaxffoxffaooxktk',
      '.klltttgtkxaoaxfffxffffaoxktk','.klttttgkxoaxfffffffffffaxktk','.klgtttgkxxffkkffffffkkffxktk',
      '.klgttttgkxffkkffffffkkffxkgk','kltggtttgkxffkkffffffkkffxkgk','kltgggttgkxafppffffffppfaxkgk',
      'ktgggggtgkxafffffkkfffffaxkgk','kggggggtgkxxaffffffffffaxkkgk','.kkkkgggtkxoxaaaaaaaaaaxokkk',
      '.....kkgkkxooxkkkkkkkkxook','.......kkxoooxgllllllgxoooxk','......kltkkxxkttggggttkxxkltk',
      '.....klttttktttgkyykgtttkttttk','....klttggtktttgywwygtttktggttk',
      '....kltgtgtktttgkyykgtttktgtgtk','....ktgggggkkkkkkkkkkkkkkgggggk'])
  }
  rect(12,37,55,15,'k')
  rect(13,38,53,3,'a');rect(13,38,53,1,'y')
  rect(14,42,51,9,'x');rect(16,43,47,7,'o')
  for(let x=16;x<64;x+=7){rect(x,43,1,7,'x');rect(x+1,43,1,7,'a');rect(x+4,44,1,1,'x')}
  rect(13,49,53,2,'x')
  if(dev){
    for(let i=0;i<17;i++){
      rect(41-Math.floor(i/4),22+i,25,1,'k')
      if(i&&i<16) rect(42-Math.floor(i/4),22+i,23,1,i===1?'h':'d')
    }
    sprite(47,28,['.t...t.','t.....t','.t...t.'])
    rect(31,38,32,1,'k')
  }else{
    for(const [x,y,col] of [[8,28,'v'],[46,29,'r'],[58,27,'t']]){
      sprite(x,y,['...kkk...','..kaaak..','..kkkkk..','...kwk...','..kwehk..','.kwweehk.','kwwvvvvek','kwvvvvvhk','khvvvvvhk','.kkkkkkk.'].map(l=>l.replaceAll('v',col)))
    }
    sprite(28,33,['.kkkkk.....kkkkk.','kafffak...kafffak','kfafafk...kfafafk','.kkkkk.....kkkkk.'])
  }
  const bubble=['..kkkkkkkkkkkkkkkkkkkkk.','.kwwwwwwwwwwwwwwwwwwwwwk','kwwwwwwwwwwwwwwwwwwwwwwk',
    'kwwwwwwwwwwwwwwwwwwwwwwk','kwwwwwwwwwwwwwwwwwwwwwwk',
    'kwwwwkkkwwwkkkwwwkkkwwwk','kwwwwkkkwwwkkkwwwkkkwwwk','kwwwwkkkwwwkkkwwwkkkwwwk',
    'kwwwwwwwwwwwwwwwwwwwwwwk','kwwwwwwwwwwwwwwwwwwwwwwk','.kwwwwwwwwwwwwwwwwwwwwk.',
    '..kkkkkwwwwkkkkkkkkkkk..','......kwwwk','.....kwwkk','.....kkk']
  sprite(52,7,bubble)
  return canvas
}
