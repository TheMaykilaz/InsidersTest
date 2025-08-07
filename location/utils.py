import json
from django.http import HttpResponse
import pandas as pd

def export_to_csv(queryset):
    data = []
    for location in queryset:
        data.append({
            'Name': location.name,
            'Description': location.description,
            'Address': location.address,
            'Average Rating': location.average_rating,
        })

    df = pd.DataFrame(data)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="locations.csv"'
    df.to_csv(path_or_buf=response, index=False)
    return response

def export_to_json(queryset):
    data = []
    for location in queryset:
        data.append({
            'name': location.name,
            'description': location.description,
            'address': location.address,
            'average_rating': location.average_rating,
            'categories': [category.name for category in location.categories.all()]
        })

    response = HttpResponse(content_type='application/json')
    response['Content-Disposition'] = 'attachment; filename="locations.json"'
    response.write(json.dumps(data, ensure_ascii=False, indent=4))
    return response
