from flask import Flask, request, redirect, url_for, flash, render_template_string
import sqlite3, os
from pathlib import Path
app=Flask(__name__)
app.secret_key=os.environ.get("SECRET_KEY","demo-only")
dbfile=Path(os.environ.get("BBD_DATA_DIR","."))/"bbd_customers.sqlite3"
dbfile.parent.mkdir(parents=True,exist_ok=True)
def db():
 c=sqlite3.connect(dbfile); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.execute("""CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id TEXT UNIQUE, demo_account TEXT UNIQUE, full_name TEXT, email TEXT UNIQUE, status TEXT DEFAULT 'Demo')""")
 if c.execute("SELECT COUNT(*) FROM customers").fetchone()[0]==0:
  c.executemany("INSERT INTO customers(customer_id,demo_account,full_name,email) VALUES(?,?,?,?)",[("BBD-1001","DEMO-001001","Amina Sample","amina@example.test"),("BBD-1002","DEMO-001002","Usman Sample","usman@example.test")])
PAGE="""<!doctype html><html lang=ha><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>BBD</title><style>body{font:16px Arial;background:#f3f6fb;color:#17233d;margin:0}header{background:#101d3a;color:white;padding:22px;font-size:22px;font-weight:bold}main{max-width:900px;margin:25px auto;padding:15px}.card{background:white;padding:20px;border:1px solid #ddd;border-radius:14px;margin:15px 0}input{padding:12px;width:95%;margin:8px 0;border:1px solid #ccd;border-radius:8px}button{padding:12px;background:#f4b942;border:0;border-radius:8px;font-weight:bold}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:10px;border-bottom:1px solid #ddd}.note{background:#fff3d2;padding:12px;border-radius:8px}</style><header>BILAL BEE DATA (BBD)</header><main><p class=note><b>MUHIMMI:</b> Demo ne kawai. Kada a saka ainihin bayanan sirri ko banki. Babu asusun banki ko karɓar kuɗi na gaske.</p><section class=card><h3>Ƙara sabon customer (gwaji)</h3>{% for m in get_flashed_messages() %}<p>{{m}}</p>{% endfor %}<form method=post><label>Sunan gwaji</label><input name=name required placeholder='Musa Demo'><label>Email na gwaji</label><input name=email type=email required placeholder='musa@example.test'><button>Ƙirƙiri demo account</button></form></section><section class=card><h3>Customer list — Admin ({{total}})</h3><table><tr><th>Suna</th><th>Customer ID</th><th>Demo account</th><th>Matsayi</th></tr>{% for x in customers %}<tr><td>{{x.full_name}}</td><td>{{x.customer_id}}</td><td>{{x.demo_account}}</td><td>{{x.status}}</td></tr>{% endfor %}</table></section><section class=card><h3>Bankuna</h3>Moniepoint: Ba a haɗa ba<br>OPay: Ba a haɗa ba<br>Wema: Ba a haɗa ba</section></main></html>"""
@app.route("/",methods=["GET","POST"])
def home():
 if request.method=="POST":
  n=request.form.get("name","").strip(); e=request.form.get("email","").strip().lower()
  try:
   with db() as c:
    k=c.execute("SELECT COALESCE(MAX(id),1000)+1 FROM customers").fetchone()[0]
    c.execute("INSERT INTO customers(customer_id,demo_account,full_name,email) VALUES(?,?,?,?)",(f"BBD-{k}",f"DEMO-{k:06d}",n,e))
   flash(f"An ƙirƙiri demo account. Customer ID: BBD-{k}")
  except sqlite3.IntegrityError: flash("An riga an yi amfani da wannan email a demo.")
  return redirect(url_for("home"))
 with db() as c: rows=c.execute("SELECT * FROM customers ORDER BY id DESC").fetchall()
 return render_template_string(PAGE,customers=rows,total=len(rows))
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
