from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf.pisa import pisaDocument
from django.conf import settings
import uuid

def save_pdf(params:dict):
    template = get_template("pdf/invoice.html")
    html = template.render(params)
    file_name = uuid.uuid4()
    
    try:
        import os
        file_path = str(settings.BASE_DIR) + f"/public/static/{file_name}.pdf"
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, "wb+") as output:
            pdf = pisaDocument(BytesIO(html.encode("UTF-8")), output)
            
        if pdf.err:
            return '', False
            
        return file_name, True
    except Exception as e:
        print(e)
        return '', False