
import requests

from django.shortcuts import render
from django.utils import timezone


def gempaterkini(request):
    url = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://data.bmkg.go.id/gempabumi/",
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()
        daftar_gempa = data["Infogempa"]["gempa"]

        gempa_terkini = []

        for gempa in daftar_gempa:
            if float(gempa["Magnitude"]) >= 5.0:
                koordinat = gempa["Coordinates"].split(",")

                gempa["latitude"] = float(koordinat[0])
                gempa["longitude"] = float(koordinat[1])

                gempa_terkini.append(gempa)

        gempa_terkini = gempa_terkini[:15]

        context = {
            "gempa": gempa_terkini,
            "waktu_update": timezone.localtime(),
            "error": None,
        }

    except requests.exceptions.RequestException as e:
        context = {
            "gempa": [],
            "waktu_update": timezone.localtime(),
            "error": str(e),
        }

    except (ValueError, KeyError, TypeError) as e:
        context = {
            "gempa": [],
            "waktu_update": timezone.localtime(),
            "error": str(e),
        }

    return render(
        request,
        "gempabumi/gempaterkini.html",
        context
    )
