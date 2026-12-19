import io
import qrcode

def generer_qr(donnees: str, box_size: int=6, border: int = 2 ) -> bytes:
    if not donnees or not str(donnees).strip():
        raise ValueError("Les donnees du QR code sont vides.")
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(str(donnees).strip())
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.getvalue()

def lire_champ(element, cle: str, defaut="—"):
    valeur = None
    if isinstance(element, dict):
        valeur = element.get(cle)
    elif hasattr(element, "keys") and cle in element.keys():
        valeur = element[cle]
    else:
        valeur = getattr(element, cle, None)
    return defaut if valeur is None or valeur == "" else valeur

def qr_emploi_groupe(groupe_nom: str, seances: list) -> str:
    nom = str(groupe_nom).strip() or "Groupe"
    if not seances:
        return f"Groupe: {nom}\nAucune seance planifiee."
    lignes = [f"Groupe: {nom}", f"Seances ({len(seances)}):"]
    for s in seances:
        jour = lire_champ(s, "jour", "Non planifie")
        creneau = lire_champ(s, "creneau")
        matiere = lire_champ(s, "matiere")
        type_brut = lire_champ(s, "type", None)
        if type_brut is None:
            type_brut = lire_champ(s, "type_seance")
        type_s = str(type_brut).upper()
        salle = lire_champ(
            s,
            "salle_nom",
            lire_champ(s, "salle", f"Salle #{lire_champ(s, 'id_salle')}"),
        )
        prof = lire_champ(s, "enseignant_nom", "")
        details_prof = f" | {prof}" if prof else ""
        lignes.append(f"- {jour} {creneau} | {matiere} ({type_s}) | {salle}{details_prof}")
    return "\n".join(lignes)