# Budžeta plānotājs

## Programmas nosaukums
Budžeta plānotājs

## Mērķis
Tīmekļa lietotne palīdz uzskaitīt ienākumus un izdevumus, aprēķināt bilanci, filtrēt ierakstus un saglabāt datus CSV failā.

## Kā lietot programmu
1. Instalē atkarības ar `python -m pip install -r requirements.txt`.
2. Palaid programmu ar `python app.py`.
3. Atver pārlūkā `http://127.0.0.1:5000`.
4. Pievieno ienākumu vai izdevumu, norādi summu, datumu un aprakstu.
5. Pārskata lapā izmanto filtrus, lai atlasītu konkrētus ierakstus.
6. Atver `/bilance`, lai redzētu ienākumus, izdevumus un kopējo bilanci atsevišķā skatā.

## Ekrānattēli
Ieteicams pievienot divus ekrānattēlus:
- galvenā lapa ar ievades formu un ierakstu sarakstu
- bilances lapa ar ienākumu un izdevumu sadalījumu

## Koda apraksts
- `app.py` satur Flask maršrutus, validāciju, CSV ielādi un saglabāšanu, filtrēšanu un bilances aprēķinus.
- `templates/index.html` veido galveno pārskata lapu ar formu, filtriem un tabulu.
- `templates/bilance.html` parāda papildu bilances lapu ar ienākumu un izdevumu sadalījumu.
- `static/style.css` satur profesionālu, responsīvu dizainu.
- `data/budget_entries.csv` tiek izveidots automātiski un glabā visus ierakstus.

## Secinājumi
Projekts demonstrē darbu ar Flask, HTML, CSS, formu apstrādi, datu validāciju, CSV failiem un lietotājam saprotamu interfeisu. Lietotne ir gatava ikdienas budžeta uzskaitei un viegli paplašināma ar papildu analītiku.
