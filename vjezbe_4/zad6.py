import asyncio
import httpx

URL = "https://catfact.ninja/fact"
BROJ_ZAHTJEVA = 8
MAX_POKUSAJA = 3
TIMEOUT = 2

# Parametar za simulacije
# True - simulacija za provjeru (očekivano 7 činjenica, 1 neuspjeh, 11 pokušaja).
# False - stvarni API (kod mene je dohvaćeno 8 činjenica u 8 pokušaja, dakle, 0 neuspješnih)
SIMULACIJA = True

pokusaji_simulacije = {}


async def simuliraj_dohvat(broj_zahtjeva):
    pokusaj = pokusaji_simulacije.get(broj_zahtjeva, 0) + 1
    pokusaji_simulacije[broj_zahtjeva] = pokusaj

    if broj_zahtjeva == 2 and pokusaj == 1:
        await asyncio.sleep(TIMEOUT + 1)  # zakasni u prvom pokušaju
    else:
        await asyncio.sleep(0.2)

    if broj_zahtjeva == 5:
        return 503, None
    return 200, f"Simulirana činjenica za zahtjev {broj_zahtjeva}."


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    if SIMULACIJA:
        return await simuliraj_dohvat(broj_zahtjeva)

    odgovor = await klijent.get(URL)
    if odgovor.status_code != 200:
        return odgovor.status_code, None
    return 200, odgovor.json()["fact"]


async def dohvati_s_ponavljanjem(klijent, broj_zahtjeva, semafor):
    odgoda = 0.5
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        async with semafor:
            try:
                status, cinjenica = await asyncio.wait_for(
                    dohvati_cinjenicu(klijent, broj_zahtjeva), timeout=TIMEOUT
                )
            except asyncio.TimeoutError:
                razlog = f"istek vremena (više od {TIMEOUT} s)"
            except httpx.HTTPError as e:
                return broj_zahtjeva, pokusaj, None, f"greška mreže ({e})"
            else:
                if status == 200:
                    return broj_zahtjeva, pokusaj, cinjenica, None
                if status != 503:
                    return broj_zahtjeva, pokusaj, None, f"HTTP status {status}"
                razlog = "503 Service Unavailable"

        if pokusaj == MAX_POKUSAJA:
            return broj_zahtjeva, pokusaj, None, razlog
        print(f"Zahtjev {broj_zahtjeva}: {razlog}, novi pokušaj za {odgoda} s")
        await asyncio.sleep(odgoda)
        odgoda *= 2


async def main():
    semafor = asyncio.Semaphore(3)
    async with httpx.AsyncClient() as klijent:
        rezultati = await asyncio.gather(
            *[
                dohvati_s_ponavljanjem(klijent, i, semafor)
                for i in range(1, BROJ_ZAHTJEVA + 1)
            ]
        )

    print()
    for broj, pokusaji, cinjenica, razlog in rezultati:
        if cinjenica is not None:
            print(f"Zahtjev {broj} ({pokusaji}. pokušaj): {cinjenica}")
        else:
            print(f"Zahtjev {broj} ({pokusaji} pokušaja): neuspjeh - {razlog}")

    uspjesni = sum(1 for r in rezultati if r[2] is not None)
    ukupno_pokusaja = sum(r[1] for r in rezultati)
    print(f"\nDohvaćeno činjenica: {uspjesni}")
    print(f"Neuspješnih zahtjeva: {len(rezultati) - uspjesni}")
    print(f"Ukupno pokušaja: {ukupno_pokusaja}")


asyncio.run(main())
