import asyncio

TIMEOUT = 1


async def dohvati_brzinu(kamera_id):
    if kamera_id == 1:
        await asyncio.sleep(0.2)
        return 48
    if kamera_id == 2:
        await asyncio.sleep(2)
        return 65
    if kamera_id == 3:
        await asyncio.sleep(0.1)
        raise ConnectionError("veza prekinuta")
    if kamera_id == 4:
        await asyncio.sleep(0.4)
        return 52


async def obradi_ocitanje(kamera_id):
    try:
        brzina = await asyncio.wait_for(dohvati_brzinu(kamera_id), timeout=TIMEOUT)
    except asyncio.TimeoutError:
        return kamera_id, None, f"istek vremena (više od {TIMEOUT} s)"
    except ConnectionError as e:
        return kamera_id, None, f"greška veze ({e})"
    return kamera_id, brzina, None


async def main():
    rezultati = await asyncio.gather(*[obradi_ocitanje(i) for i in range(1, 5)])

    for kamera_id, brzina, razlog in rezultati:
        if brzina is not None:
            print(f"Kamera {kamera_id}: {brzina} km/h")
        else:
            print(f"Kamera {kamera_id}: neuspjeh - {razlog}")

    uspjesne = [brzina for _, brzina, _ in rezultati if brzina is not None]
    if uspjesne:
        print(f"\nProsječna brzina: {sum(uspjesne) / len(uspjesne):.1f} km/h")
    else:
        print("\nNema uspješnih očitanja, prosječnu brzinu nije moguće izračunati.")


asyncio.run(main())

# Odgovor na pitanje:
#
# Ako sve četiri kamere zakasne, za svaku se ispisuje "neuspjeh - istek vremena", a lista uspješnih 
# očitanja je prazna. Bez provjere bi dijeljenje s nulom bacilo ZeroDivisionError. 
# Ovdje se umjesto toga ispisuje poruka da prosjek nije moguće izračunati, točnije
# "Nema uspješnih očitanja, prosječnu brzinu nije moguće izračunati."
