class PSTGeo:
    def normalize(self, lat, lon):
        return (max(-90.0, min(90.0, float(lat))), ((float(lon) + 180.0) % 360.0) - 180.0)
