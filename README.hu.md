# Delivery Promise Control Tower

**A kiszállított rendelések 57%-a az ígértnél később érkezik. Ez a Power BI riport megmutatja, miért, és ki is próbálhatod benne a megoldást.**

[English](README.md)

## Mit mond az adat?

| Megállapítás | Bizonyíték | Milyen döntést támogat? |
|---|---|---|
| A First Class egyszer sem tartotta be az ígéretét | 1 napot ígér, mindig 2 nap. Mind a 9602 kiszállított rendelés késett. | Ígérjünk 2 napot |
| A Same Day pénzfeldobás | 52% aznap, 48% másnap érkezik | Ígérjünk 1 napot |
| A Second Class nem gyorsabb a Standardnál | Mindkettő 2–6 nap, egyenletes eloszlással | Gyorsítsuk fel, vagy vonjuk össze a kettőt |
| Nem a hely, a szegmens vagy a szezon az ok | A késési arány 60 ponttal tér el a szállítási módok között, de csak 7-tel a régiók és 1-gyel a piacok között | Ne indítsunk regionális javítóprogramot |
| Kevés tétel okozza a veszteség nagy részét | A tételek 9%-a adja a veszteséges tételeken elbukott 3,9 millió dollár 85%-át | Először ezeket nézzük át, ne a kedvezményeket |

Ha a First Class és a Same Day egy nappal többet ígér, az időben teljesítés **43%-ról 61%-ra** nő. Az átlagos ígéret közben csak 2,9-ről 3,1 napra változik.

## Megnyitás

1. Klónozd a repót, és nyisd meg a `DeliveryPromise.pbip` fájlt a Power BI Desktopban.
2. **Adatok átalakítása > Paraméterek szerkesztése**: a `DataFolder` legyen a klónozott `data` mappa teljes útvonala.
3. Nyomd meg a **Frissítés** gombot.

## Mire figyelj?

- A késési arányban nincsenek benne a lemondott szállítások. Velük együtt 55% lenne.
- A szimulátor változatlan keresletet feltételez. A hosszabb ígéret vevőket is elvihet, ezért előbb kis csoporton érdemes kipróbálni.
- A késés költségét te adod meg. Az alapértelmezett 10 dollár csak helykitöltő.
- Az adat részben mesterségesnek tűnik, ezért a projekt a módszert mutatja be, nem egy valódi cég helyzetét.

A felépítés, az adatforrás és a licenc az [angol leírásban](README.md) olvasható.
