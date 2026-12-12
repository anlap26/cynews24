# -*- coding: utf-8 -*-
"""Client-side calculator for Cyprus capital gains tax on a property sale.

The page text uses the token {{calc:cgt}}. build.py calls html(l) for the widget and writes js() to
/assets/js/cgt-calc.js. All figures come from the Tax Department pages listed in the article sources:
the 20% rate, the lifetime exemptions and the inflation (indexation) table in cy_cpi.json.
"""
import html as _h
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JS_PATH = "/assets/js/cgt-calc.js"
VERSION = "20261212"

L = {
 "en": dict(locale="en-GB", title="Capital gains tax calculator (property sale in Cyprus)",
  intro="Fill in the sale and the costs. Nothing is sent anywhere: the sum is done in your browser with the Tax Department's inflation table.",
  sale="Sale", price="Sale price, €", sm="Month of sale", sy="Year of sale",
  buy="Acquisition", cost="Purchase price (or value on 1 January 1980), €", bm="Month of purchase", by="Year of purchase", before80="Before 1980 (enter the value on 1 Jan 1980)",
  imp="Building and improvement costs (pool, extension, central heating), €", im="Month the work was finished", iy="Year the work was finished", none="No improvements",
  sellc="Selling costs (transfer fees, agent, legal, valuation, loan interest), €", sellnote="Not indexed.",
  ex="Lifetime exemption", ex0="Do not claim an exemption", ex1="General exemption (any property)", ex2="Exemption for your own home (conditions apply)", ex3="Exemption for farmland sold by a farmer",
  used="Exemption already used on earlier sales, €", go="Calculate", reset="Reset",
  r_title="Result", r_idxs="Index for the month before the sale", r_idxb="Index for the month of purchase", r_idxi="Index for the month the work was finished",
  r_cost="Indexed cost", r_imp="Indexed improvements", r_sell="Selling costs", r_gain="Gain before exemption", r_ex="Exemption applied", r_tax_base="Taxable gain", r_tax="Capital gains tax (20%)", r_net="Left after tax and costs",
  w_loss="No gain after the costs, so no tax in this estimate.", w_fall="The index in the purchase month is higher than in the sale month, so the indexed cost is lower than the cost. The Tax Department's form decides how this case is treated.",
  w_latest="The index for the month before the sale is not published yet, so the latest published index (%m) is used.", w_old="A sale before 2026: the old exemption amounts are used (€17,086 / €25,629 / €85,430).",
  w_bad="Enter the sale price and the purchase cost.", w_date="The purchase date is after the sale date.", w_home="The home exemption needs at least five years of own residence on up to 1,500 m² of land.",
  note="An estimate, not a tax ruling: the Tax Department's form TD401 is the calculation that counts. Other adjustments in that form, for example for allowances claimed on a let property, are not in this calculator."),
 "ru": dict(locale="ru-RU", title="Калькулятор налога на прирост капитала при продаже недвижимости на Кипре",
  intro="Введите данные продажи и расходы. Ничего никуда не отправляется: расчёт идёт в вашем браузере по таблице инфляции Налогового департамента.",
  sale="Продажа", price="Цена продажи, €", sm="Месяц продажи", sy="Год продажи",
  buy="Покупка", cost="Цена покупки (или стоимость на 1 января 1980 года), €", bm="Месяц покупки", by="Год покупки", before80="До 1980 года (введите стоимость на 1 января 1980)",
  imp="Затраты на строительство и улучшения (бассейн, пристройка, отопление), €", im="Месяц окончания работ", iy="Год окончания работ", none="Улучшений не было",
  sellc="Расходы на продажу (сбор за переоформление, агент, юрист, оценка, проценты по кредиту), €", sellnote="Не индексируются.",
  ex="Пожизненная льгота", ex0="Не применять льготу", ex1="Общая льгота (любая недвижимость)", ex2="Льгота на собственное жильё (есть условия)", ex3="Льгота на сельхозземлю, которую продаёт фермер",
  used="Уже использованная льгота по прошлым продажам, €", go="Рассчитать", reset="Сбросить",
  r_title="Результат", r_idxs="Индекс за месяц, предшествующий продаже", r_idxb="Индекс за месяц покупки", r_idxi="Индекс за месяц окончания работ",
  r_cost="Индексированная стоимость", r_imp="Индексированные улучшения", r_sell="Расходы на продажу", r_gain="Прирост до льготы", r_ex="Применённая льгота", r_tax_base="Облагаемый прирост", r_tax="Налог на прирост капитала (20%)", r_net="Остаётся после налога и расходов",
  w_loss="После расходов прироста нет, поэтому в этой оценке налога нет.", w_fall="Индекс месяца покупки выше индекса месяца продажи, поэтому индексированная стоимость получилась ниже цены покупки. Как поступить в этом случае, решает форма Налогового департамента.",
  w_latest="Индекс за месяц, предшествующий продаже, ещё не опубликован, поэтому взят последний опубликованный (%m).", w_old="Продажа до 2026 года: применены прежние размеры льгот (€17 086 / €25 629 / €85 430).",
  w_bad="Введите цену продажи и стоимость покупки.", w_date="Дата покупки позже даты продажи.", w_home="Льгота на жильё требует не менее пяти лет проживания собственника на участке до 1500 кв. м.",
  note="Это оценка, а не налоговое заключение: считается по форме Т.Ф.401 Налогового департамента. Прочие корректировки этой формы, например по вычетам для сдаваемого объекта, в калькулятор не входят."),
}
L["el"] = L["en"]


def _cpi():
    with open(os.path.join(HERE, "cy_cpi.json"), encoding="utf8") as f:
        return json.load(f)


def html(l, js_url=JS_PATH):
    t = L.get(l, L["en"])
    e = lambda x: _h.escape(str(x), quote=True)
    i18n = e(json.dumps(t, ensure_ascii=False))
    def opt(vals, sel=None):
        return "".join('<option value="%s"%s>%s</option>' % (v, " selected" if v == sel else "", lab) for v, lab in vals)
    months = [(i, "%02d" % i) for i in range(1, 13)]
    sale_years = [(y, y) for y in range(2024, 2028)]
    buy_years = [(0, t["before80"])] + [(y, y) for y in range(2026, 1979, -1)]
    imp_years = [(0, t["none"])] + [(y, y) for y in range(2026, 1979, -1)]
    f = lambda k, label, extra="": ('<label class="cgt-f"><span>%s</span><input type="number" inputmode="decimal" min="0" step="any" id="cgt-%s" %s></label>' % (e(label), k, extra))
    return (
     '<style>.cgt{border:1px solid #dcdfe3;border-radius:10px;padding:18px;margin:22px 0;background:#f8f9fa}.cgt h2{margin-top:0}.cgt fieldset{border:0;padding:0;margin:0 0 14px}.cgt legend{font-weight:700;margin-bottom:6px}'
     '.cgt-f{display:block;margin:0 0 10px}.cgt-f span{display:block;font-size:.92em;margin-bottom:3px}.cgt input,.cgt select{width:100%%;max-width:420px;padding:8px;border:1px solid #b9bec5;border-radius:6px;font:inherit;box-sizing:border-box}'
     '.cgt-row{display:flex;gap:10px;flex-wrap:wrap}.cgt-row .cgt-f{flex:1 1 150px}.cgt button{padding:9px 18px;border-radius:6px;border:1px solid #b8501a;background:#b8501a;color:#fff;font:inherit;cursor:pointer;margin-right:8px}.cgt button.alt{background:#fff;color:#b8501a}'
     '.cgt-out{margin-top:16px}.cgt-out table{width:100%%;border-collapse:collapse}.cgt-out td{padding:6px 8px;border-bottom:1px solid #dcdfe3}.cgt-out td+td{text-align:right;white-space:nowrap}.cgt-out tr.tot td{font-weight:700;font-size:1.1em}.cgt-warn{color:#8a3b00;margin:8px 0}.cgt-note{font-size:.9em;color:#5a5f66}</style>'
     '<section class="cgt" id="cgt-calc" aria-label="%s" data-i18n="%s" data-src="%s"><h2>%s</h2><p>%s</p>'
     '<form id="cgt-form" novalidate>'
     '<fieldset><legend>%s</legend>%s<div class="cgt-row"><label class="cgt-f"><span>%s</span><select id="cgt-sm">%s</select></label><label class="cgt-f"><span>%s</span><select id="cgt-sy">%s</select></label></div></fieldset>'
     '<fieldset><legend>%s</legend>%s<div class="cgt-row"><label class="cgt-f"><span>%s</span><select id="cgt-bm">%s</select></label><label class="cgt-f"><span>%s</span><select id="cgt-by">%s</select></label></div>'
     '%s<div class="cgt-row"><label class="cgt-f"><span>%s</span><select id="cgt-im">%s</select></label><label class="cgt-f"><span>%s</span><select id="cgt-iy">%s</select></label></div>'
     '%s<p class="cgt-note">%s</p></fieldset>'
     '<fieldset><legend>%s</legend><label class="cgt-f"><select id="cgt-ex">%s</select></label>%s</fieldset>'
     '<button type="submit">%s</button><button type="reset" class="alt">%s</button></form>'
     '<div class="cgt-out" id="cgt-out" aria-live="polite"></div><p class="cgt-note">%s</p></section>'
     '<script src="%s?v=%s" defer></script>'
    ) % (
     e(t["title"]), i18n, e(_cpi()["url"]), e(t["title"]), e(t["intro"]),
     e(t["sale"]), f("price", t["price"], 'placeholder="350000"'), e(t["sm"]), opt(months, 12), e(t["sy"]), opt(sale_years, 2026),
     e(t["buy"]), f("cost", t["cost"], 'placeholder="200000"'), e(t["bm"]), opt(months, 3), e(t["by"]), opt(buy_years, 2012),
     f("imp", t["imp"], 'placeholder="0"'), e(t["im"]), opt(months, 1), e(t["iy"]), opt(imp_years, 0),
     f("sellc", t["sellc"], 'placeholder="10000"'), e(t["sellnote"]),
     e(t["ex"]), opt([(0, t["ex0"]), (1, t["ex1"]), (2, t["ex2"]), (3, t["ex3"])], 1), f("used", t["used"], 'placeholder="0"'),
     e(t["go"]), e(t["reset"]), e(t["note"]),
     js_url, VERSION)


def js():
    cpi = _cpi()["index"]
    data = json.dumps(cpi, separators=(",", ":"))
    return JS.replace("__CPI__", data)


JS = r"""(function(){
var root=document.getElementById('cgt-calc'); if(!root) return;
var T={}; try{T=JSON.parse(root.getAttribute('data-i18n'));}catch(x){}
var CPI=__CPI__;
var BASE=67.15;
function pad(n){return (n<10?'0':'')+n;}
function key(y,m){return y+'-'+pad(m);}
function latest(){var k=Object.keys(CPI).sort();return k[k.length-1];}
function num(id){var v=String(document.getElementById(id).value||'').replace(/\s/g,'').replace(',','.');var n=parseFloat(v);return isFinite(n)&&n>0?n:0;}
function val(id){return parseInt(document.getElementById(id).value,10)||0;}
function fmt(n){return new Intl.NumberFormat(T.locale||'en-GB',{style:'currency',currency:'EUR',maximumFractionDigits:0}).format(Math.round(n));}
function idxAt(y,m){ if(y===0||y<1980) return BASE; var v=CPI[key(y,m)]; return v; }
function calc(){
  var out=document.getElementById('cgt-out'); var warns=[]; var rows=[];
  var price=num('cgt-price'), cost=num('cgt-cost'), imp=num('cgt-imp'), sell=num('cgt-sellc'), used=num('cgt-used');
  var sy=val('cgt-sy'), sm=val('cgt-sm'), by=val('cgt-by'), bm=val('cgt-bm'), iy=val('cgt-iy'), im=val('cgt-im'), ex=val('cgt-ex');
  if(!price||!cost){out.innerHTML='<p class="cgt-warn">'+T.w_bad+'</p>';return;}
  if(by>0 && (by>sy||(by===sy&&bm>sm))){out.innerHTML='<p class="cgt-warn">'+T.w_date+'</p>';return;}
  var py=sy, pm=sm-1; if(pm===0){pm=12;py=sy-1;}
  var iS=CPI[key(py,pm)];
  if(!iS){var lk=latest();iS=CPI[lk];warns.push(T.w_latest.replace('%m',lk));}
  var iB=idxAt(by,bm); var indCost=cost*iS/iB;
  var indImp=0, iI=null;
  if(imp>0 && iy>0){iI=idxAt(iy,im); if(iI){indImp=imp*iS/iI;} else {indImp=imp;}}
  else if(imp>0){indImp=imp;}
  if(iB>iS) warns.push(T.w_fall);
  var gain=price-indCost-indImp-sell;
  var old=sy<2026;
  var amounts=old?{1:17086,2:85430,3:25629}:{1:30000,2:150000,3:50000};
  var cap=old?85430:150000;
  var avail=0; if(ex>0){avail=Math.max(0,Math.min(amounts[ex],cap-used));}
  if(old) warns.push(T.w_old);
  if(ex===2) warns.push(T.w_home);
  var taxable=0, applied=0, tax=0;
  if(gain>0){applied=Math.min(avail,gain);taxable=gain-applied;tax=taxable*0.2;} else {warns.push(T.w_loss);}
  rows.push([T.r_idxs+' ('+key(py,pm)+')',iS.toFixed(2)]);
  rows.push([T.r_idxb,(by>0?key(by,bm)+': ':'1980-01: ')+iB.toFixed(2)]);
  if(iI) rows.push([T.r_idxi+' ('+key(iy,im)+')',iI.toFixed(2)]);
  rows.push([T.r_cost,fmt(indCost)]);
  if(imp>0) rows.push([T.r_imp,fmt(indImp)]);
  rows.push([T.r_sell,fmt(sell)]);
  rows.push([T.r_gain,fmt(gain)]);
  rows.push([T.r_ex,fmt(applied)]);
  rows.push([T.r_tax_base,fmt(Math.max(0,taxable))]);
  var html='<h3>'+T.r_title+'</h3><table><tbody>';
  for(var i=0;i<rows.length;i++){html+='<tr><td>'+rows[i][0]+'</td><td>'+rows[i][1]+'</td></tr>';}
  html+='<tr class="tot"><td>'+T.r_tax+'</td><td>'+fmt(tax)+'</td></tr>';
  html+='<tr><td>'+T.r_net+'</td><td>'+fmt(price-sell-tax)+'</td></tr></tbody></table>';
  for(var w=0;w<warns.length;w++){html+='<p class="cgt-warn">'+warns[w]+'</p>';}
  out.innerHTML=html;
}
var form=document.getElementById('cgt-form');
form.addEventListener('submit',function(ev){ev.preventDefault();calc();});
form.addEventListener('reset',function(){document.getElementById('cgt-out').innerHTML='';});
})();
"""
