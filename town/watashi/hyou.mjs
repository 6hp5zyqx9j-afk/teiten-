// 間取りの小さな表を読む手本。表の決まりは hyou.py。yomu(表) → {階,床,外,部屋,壁,戸,窓,南,階段}（敷地の座標、m）
const NA=["玄関", "ホール", "廊下", "便所", "物入れ", "洗面", "風呂", "台所", "居間", "居間台所", "食堂", "寝室", "洋室", "和室", "縁側", "押し入れ", "階段", "納戸"], KI=['開口', '開き戸', '折れ戸', '引き戸', '引き戸2', '階段口', 'ふすま', '障子', '硝子戸'], MA=['玄関', '勝手口', '掃き出し', '腰窓', '細窓', 'すり', "玄関引き戸"], MEN='FBLR', U=.2275, r3=v=>Math.round(v*1000)/1000;
export function yomu(O){
  let p=0; const t=()=>O[p++], n4=()=>[t(),t(),t(),t()], m=v=>v/1000;
  if(t()!==1) throw new Error('知らない版');
  const n=t(), S=t(), x0=m(t()), y0=m(t()), X=i=>r3(x0+i*U), Y=i=>r3(y0+i*U), q4=()=>{const a=n4(); return [X(a[0]),X(a[1]),Y(a[2]),Y(a[3])]};
  const J={階:n,床:Array.from({length:n},(_,f)=>r3(.45+2.85*f)),外:Array.from({length:n},()=>n4().map(m)),部屋:[],壁:[],戸:[],窓:[],南:MEN[S],階段:null};
  for(let c=t();c--;){const f=t(),k=t(),u=t(),q=t(); J.部屋.push({階:f,名:NA[k],階段の下:!!u,四角:Array.from({length:q},q4)})}
  for(let c=t();c--;){const f=t(),k=t(),a=t(),u=t(),v=t(),A=k?X:Y,B=k?Y:X; J.壁.push({階:f,向き:'xy'[k],at:A(a),u:[B(u),B(v)]})}
  for(let c=t();c--;){const f=t(),k=t(),a=t(),u=t(),v=t(),s=t(),g=t(),h=t(); J.戸.push({階:f,向き:'xy'[k],at:(k?X:Y)(a),u:[m(u),m(v)],種類:KI[s],間:[NA[g],NA[h]]})}
  if(t()){const r=q4(),a=n4().map(m); J.階段={四角:r,上がり口:a.slice(0,2),下り口:a.slice(2)}}
  for(let c=t();c--;){const f=t(),k=t(),a=t(),b=t(),u=t(),v=t(),s=t(),r=t(); J.窓.push({階:f,面:MEN[k],u:[m(a),m(b)],z:[m(u),m(v)],種類:MA[s],部屋:NA[r]})}
  if(p!==O.length) throw new Error('表の長さが合わない'); return J}
