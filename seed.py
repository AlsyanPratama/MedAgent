from google.cloud import firestore

db = firestore.Client()

doctors = [
    {"id": "d1", "name": "dr. Sari Wulandari", "specialty": "umum", "slots": ["Senin 09:00", "Senin 10:00", "Rabu 14:00"]},
    {"id": "d2", "name": "dr. Budi Santoso, Sp.PD", "specialty": "penyakit dalam", "slots": ["Selasa 10:00", "Kamis 13:00"]},
    {"id": "d3", "name": "dr. Rina Kusuma, Sp.A", "specialty": "anak", "slots": ["Senin 15:00", "Jumat 09:00"]},
    {"id": "d4", "name": "dr. Andi Prakoso, Sp.JP", "specialty": "jantung", "slots": ["Rabu 08:00", "Jumat 11:00"]},
]

for d in doctors:
    doc_id = d.pop("id")
    db.collection("doctors").document(doc_id).set(d)

print("Seed selesai:", len(doctors), "dokter (data dummy)")
