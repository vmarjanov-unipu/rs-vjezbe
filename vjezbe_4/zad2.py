import asyncio
import httpx

URL = "https://catfact.ninja/fact"


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    odgovor = await klijent.get(URL)
    odgovor.raise_for_status()
    podaci = odgovor.json()
    print(f"Primljen odgovor na zahtjev {broj_zahtjeva}")
    return broj_zahtjeva, podaci["fact"], podaci["length"]


async def main():
    async with httpx.AsyncClient() as klijent:
        rezultati = await asyncio.gather(
            *[dohvati_cinjenicu(klijent, i) for i in range(1, 6)]
        )

    broj, cinjenica, duljina = max(rezultati, key=lambda r: r[2])
    print("\nNAJDULJA ČINJENICA\n------------------")
    print(f"Tekst: {cinjenica}")
    print(f"Duljina: {duljina}")
    print(f"Broj zahtjeva: {broj}")


asyncio.run(main())
