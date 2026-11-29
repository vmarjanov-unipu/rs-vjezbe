import asyncio
import time


async def posalji_zahtjev(kamera_id, trajanje):
    print(f"Kamera {kamera_id}: zahtjev poslan")
    await asyncio.sleep(trajanje)
    print(f"Kamera {kamera_id}: odgovor primljen")
    return f"Kamera {kamera_id}"


async def main():
    kamere = [(1, 3), (2, 1), (3, 2)]

    print("SEKVENCIJALNO\n-------------")
    start = time.perf_counter()
    rezultati = []
    for kamera_id, trajanje in kamere:
        rezultati.append(await posalji_zahtjev(kamera_id, trajanje))
    trajanje_sek = time.perf_counter() - start
    print(f"Rezultati: {rezultati}")
    print(f"Trajanje: {trajanje_sek:.2f} s\n")

    print("KONKURENTNO\n-----------")
    start = time.perf_counter()
    rezultati = await asyncio.gather(
        *[posalji_zahtjev(kamera_id, trajanje) for kamera_id, trajanje in kamere]
    )
    trajanje_konk = time.perf_counter() - start
    print(f"Rezultati: {rezultati}")
    print(f"Trajanje: {trajanje_konk:.2f} s")


asyncio.run(main())

# Odgovori na pitanja:
#
# Sekvencijalno bi bilo 3 + 1 + 2 = 6 sekundi (cca), jer se svaki zahtjev čeka prije slanja sljedećeg.
# Konkurentno: cca 3 s, odnosno onoliko koliko traje najsporiji zahtjev, ovdje bi to bila kamera 1.
#
# Redoslijed: u konkurentnoj inačici odgovori stižu redom 2, 3, 1 (najkraće čekanje prvo), 
# no, lista koju vraća gather() je ['Kamera 1', 'Kamera 2', 'Kamera 3'] jer gather() 
# rezultate slaže redoslijedom kojim su mu korutine predane, a ne redoslijedom kojim su završile.
