import streamlit as st
import pandas as pd
from io import BytesIO
from html import escape
from pathlib import Path
st.set_page_config(page_title='Enterprise Risk Management Dashboard',layout='wide',initial_sidebar_state='expanded')
st.markdown('<style>'+Path(__file__).with_name('dashboard.css').read_text()+'</style>',unsafe_allow_html=True)
period=st.sidebar.selectbox('Periode',['November 2026','Desember 2026','Januari 2027','Februari 2027','Maret 2027'])
modules=['Financial Risk','Performance','Project','Asset Health','Primary Energy','Early Warning Iklim & Cuaca','Risk Overview']
page=st.sidebar.radio('Navigasi',['Enterprise Risk Management']+modules+['Input Database'],label_visibility='collapsed')
st.sidebar.caption('PLN Nusantara Power • DEMO')
st.sidebar.caption('Fullscreen: tekan F11 pada browser')
def df(rows,cols): return pd.DataFrame(rows,columns=cols)
def seed():
 return {
 'Financial Risk':df([['Makro Ekonomi','Harga ICP Oktober 2026: USD117,24 per barel (ilustrasi)'],['Kurs USD/IDR','16500'],['Eksposur USD','670000000'],['Update','15 Nov 2026']],['Indikator','Nilai']),
 'Performance':df([[g,n,'—','—','—'] for g,ns in [('OPERASI',['EAF PLTU','EAF Non-PLTU','EFOR PLTU','EFOR Non-PLTU','SFC Batubara','SFC Gas']),('KEUANGAN',['EBITDA','BPP kWh','Pendapatan','Laba Asosiasi','Cash Dividend JVC'])] for n in ns],['Kelompok','Indikator','Pesimis','Realistis','Optimis']),
 'Project':df([['PLTU Batubara Unit 3',95,3.20],['PLTG Kaltim Peaker',78,2.10],['PLTS Nusa 100 MW',70,1.50],['Retrofit PLTU Unit 1–2',65,.98],['Jaringan Transmisi 150 kV',58,.85]],['Proyek','Progress (%)','Biaya (Rp T)']),
 'Asset Health':df([['Business As Usual','700 Unit Pembangkit'],['Optimalisasi','10 Pembangkit; Blok 2 Muarawar; Blok 2 Gresik'],['Demolish','3 Pembangkit; PLTU 1 & 2 Gresik'],['WLC Equipment','Proyeksi EAT Pembangkit; Keputusan Eksekusi Program RKAP'],['Equipment Next Failure','BFP #3 MKR: 3 bulan; Air Heater #1 PTN: 6 bulan'],['EAF (%)','Prediksi pencapaian Juni 2027: —']],['Indikator','Nilai']),
 'Primary Energy':df([['HOP Batubara',220.39,218.11,'hari'],['Gas Supply',1220,1200,'BBTU'],['Mill Performance',0,0,'%'],['Fan Performance',0,0,'%'],['Tube Boiler Performance',0,0,'%']],['Indikator','Aktual','Target','Satuan']),
 'Early Warning Iklim & Cuaca':df([['Potensi Limpas','PLTA Cirata','High'],['Potensi Limpas','PLTA Sengguruh','Moderate'],['Potensi Kering','PLTA Bakaru','Moderate'],['Potensi Kering','PLTA Kotopanjang','Moderate'],['Tanah Longsor','UP Brantas','High'],['Tanah Longsor','UP Pacitan','Moderate'],['Cuaca Ekstrem','Pacitan','High']],['Ancaman','Unit','Level']),
 'Risk Overview':df([['R001','Gangguan pasokan energi primer','High','Evaluasi stok dan pengiriman'],['R002','Keterlambatan proyek','High','Review critical path']],['Risk ID','Risiko','Level','Mitigasi'])}
if 'db' not in st.session_state: st.session_state.db={}
if period not in st.session_state.db: st.session_state.db[period]=seed()
d=st.session_state.db[period]
def e(v): return escape(str(v))
def val(m,k,default='—'):
 t=d[m]; a=t.loc[t['Indikator']==k,'Nilai']; return e(a.iloc[0]) if len(a) else default
def tbl(t): return t.to_html(index=False,escape=True,border=0,classes='tiny')
def card(title,color,body): return f'<section class="panel" style="--accent:{color}"><div class="panelhead">{title}</div><div class="panelbody">{body}</div></section>'
def green(x): return f'<div class="green">{x}</div>'
def dot(s): return '<span class="dot" style="background:'+({'High':'#ff3456','Moderate':'#f9db59','Low':'#63d581'}.get(str(s),'#aaa'))+'"></span>'
def render():
 f=card('▤ &nbsp; Financial Risk','#0798f4',f'<div class="macro"><b>Makro Ekonomi<br><small>Top Issues</small></b><div class="white">{val("Financial Risk","Makro Ekonomi")}</div></div><hr><div class="stress"><b>Stress Test</b><span>Depresiasi</span><span>Harga Energi Primer</span><span>Force Outage</span></div><div class="update">Update: {val("Financial Risk","Update")}</div>')
 t=d['Performance']; p=card('◷ &nbsp; Performance','#963af4','<div class="two">'+''.join('<div class="tablebox"><div class="subhead">KINERJA '+g+'</div>'+tbl(t[t.Kelompok==g].drop(columns='Kelompok'))+'</div>' for g in ['OPERASI','KEUANGAN'])+'</div><div class="update">Data skenario • '+e(period)+'</div>')
 t=d['Project']; avg=t['Progress (%)'].mean() if len(t) else 0; cost=t['Biaya (Rp T)'].sum(); rows=''.join(f'<div class="projectrow"><span>{e(r[0])}</span><div class="track"><i style="width:{max(0,min(100,float(r[1] or 0)))}%"></i></div><b>{e(r[1])}%</b><span>Rp {float(r[2] or 0):.2f} T</span></div>' for r in t.fillna(0).itertuples(index=False,name=None))
 j=card('▱ &nbsp; Project','#ffb900',f'<div class="kpis"><div>Total Proyek<strong>{len(t)}</strong></div><div>Progress<strong>{avg:.0f}%</strong></div><div>Realisasi Biaya<strong>Rp {cost:.2f} T</strong></div></div><div class="yellow">Progress Portofolio Proyek</div><div class="projectrow heading"><span>Proyek</span><span>Progress</span><span></span><span>Biaya</span></div>{rows}')
 a=card('♟ &nbsp; Asset Health','#00bfa9','<b>PLANNING</b>'+green('<b>WLC (WHOLE LIFE COST) PEMBANGKIT</b><div class="three">'+''.join(f'<div>{k}<br><b>{val("Asset Health",k)}</b></div>' for k in ['Business As Usual','Optimalisasi','Demolish'])+'</div>')+green('<b>WLC EQUIPMENT</b><br>'+val('Asset Health','WLC Equipment'))+'<hr><b>EARLY WARNING &nbsp; <span class="yellow">Prediksi 6 bulan ke depan</span></b><div class="two">'+green('<b>EQUIPMENT NEXT FAILURE</b><br>'+val('Asset Health','Equipment Next Failure'))+green('<b>EAF (%)</b><br>'+val('Asset Health','EAF (%)'))+'</div>')
 t=d['Primary Energy'];
 def fuel(k):
  z=t[t.Indikator==k];
  if z.empty:return '—'
  r=z.iloc[0];return dot('Low' if r.Aktual>=r.Target else 'High')+f' <b>{e(r.Aktual)} {e(r.Satuan)}</b><br>Target ≥ {e(r.Target)}'
 n=card('♨ &nbsp; Primary Energy','#f41c58','<div class="two"><div><div class="cyan">HOP BATUBARA<br>REAL VS TARGET</div>'+green(fuel('HOP Batubara'))+'</div><div><div class="subhead">LOW RANK COAL IMPACT | EQUIPMENT AVAILABILITY</div><div class="three">'+''.join('<div class="outline">'+e(k)+'<br>'+e(t.loc[t.Indikator==k,'Aktual'].iloc[0])+'%</div>' for k in ['Mill Performance','Fan Performance','Tube Boiler Performance'] if k in t.Indikator.values)+'</div></div></div><hr><div class="two"><div><div class="cyan">GAS SUPPLY SECURITY<br>REAL VS TARGET</div>'+green(fuel('Gas Supply'))+'</div><div class="outline">COAL SUPPLY SECURITY<br>Monitoring pasokan batubara</div></div><hr><b>REKOMENDASI (DEMO)</b><br>Evaluasi stok batubara dan jadwal pengiriman.')
 t=d['Early Warning Iklim & Cuaca'];
 def haz(k):return ''.join('<div>'+e(r.Unit)+' '+dot(r.Level)+'</div>' for r in t[t.Ancaman==k].itertuples()) or '—'
 w=card('☁ &nbsp; Early Warning Iklim & Cuaca','#ffb600','<small>Prediksi 3 bulan ke depan</small>'+green('<div class="two"><div><b>POTENSI LIMPAS</b>'+haz('Potensi Limpas')+'</div><div><b>POTENSI KERING</b>'+haz('Potensi Kering')+'</div></div>')+'<b>POTENSI TANAH LONGSOR</b><div class="inline">'+haz('Tanah Longsor')+'</div><hr><b>POTENSI CUACA EKSTREM</b><div class="inline">'+haz('Cuaca Ekstrem')+'</div><hr><b>REKOMENDASI (DEMO)</b><br>Validasi prakiraan cuaca dan kesiapan mitigasi unit.')
 st.markdown('<div class="dash"><div class="section">◎ &nbsp; STRATEGIS</div><div class="cards strategic">'+f+p+j+'</div><div class="section">⚙ &nbsp; OPERASIONAL</div><div class="cards operational">'+a+n+w+'</div><div class="legend"><i></i> Rencana pengembangan dashboard Tahap I (Semester I 2027) • DATA DUMMY</div></div>',unsafe_allow_html=True)
st.markdown(f'<div class="top"><div><h1>ENTERPRISE RISK MANAGEMENT DASHBOARD</h1><span>PLN Nusantara Power</span></div><small>▦ Periode: {e(period)}</small></div>',unsafe_allow_html=True)
if page=='Enterprise Risk Management': render()
elif page=='Input Database':
 st.subheader('Input Database — '+period)
 m=st.selectbox('Modul',modules)
 edited=st.data_editor(d[m],num_rows='dynamic',use_container_width=True,key=period+m)
 if st.button('Simpan perubahan',type='primary'):
  d[m]=edited.dropna(how='all').copy();st.success('Tersimpan dalam sesi ini.')
 b=BytesIO()
 with pd.ExcelWriter(b,engine='openpyxl') as writer:
  for k,v in d.items():v.to_excel(writer,sheet_name=k[:31],index=False)
 st.download_button('Unduh backup Excel',b.getvalue(),file_name='ERIS_backup.xlsx')
 upload=st.file_uploader('Pulihkan backup Excel',type=['xlsx'])
 if upload and st.button('Import backup'):
  x=pd.read_excel(upload,sheet_name=None); expected=seed(); new={}
  for k,v in expected.items():
   z=x.get(k[:31]);
   if z is not None and list(z.columns)==list(v.columns):new[k]=z
  if len(new)==len(expected):
   st.session_state.db[period]=new
   for k in modules:st.session_state.pop(period+k,None)
   st.success('Backup diimpor. Pindah menu untuk melihat hasil.')
  else:st.error('Format backup tidak sesuai.')
 st.info('Data demo tersimpan dalam sesi browser, bukan database permanen. Unduh backup sebelum menutup aplikasi.')
else:
 st.subheader(page);st.dataframe(d[page],use_container_width=True,hide_index=True)
 if page=='Financial Risk':
  change=st.slider('Depresiasi rupiah (%)',0,30,5)
  try: impact=float(val(page,'Kurs USD/IDR'))*float(val(page,'Eksposur USD'))*change/100;st.metric('Tambahan biaya ilustratif',f'Rp {impact/1e9:,.2f} miliar')
  except ValueError:st.warning('Isi kurs dan eksposur sebagai angka.')
