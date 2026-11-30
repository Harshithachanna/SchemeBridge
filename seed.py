from app import create_app, db
from app.models import Scheme

app = create_app()

with app.app_context():

    schemes = [

        Scheme(
            scheme_name="PM-KISAN",
            department="Ministry of Agriculture",
            category="Agriculture",
            government_type="Central",
            description="Income support scheme for eligible farmer families.",
            benefits="Financial assistance of ₹6,000 per year, subject to scheme rules.",
            min_age=18,
            max_income=None,
            occupation="Farmer",
            documents="Aadhaar, Bank Account Details, Land Records",
            official_url="https://pmkisan.gov.in/",
            status="Approved"
        ),

        Scheme(
            scheme_name="Ayushman Bharat PM-JAY",
            department="Ministry of Health",
            category="Healthcare",
            government_type="Central",
            description="Health coverage for eligible beneficiary families.",
            benefits="Health coverage up to ₹5 lakh per eligible family per year, subject to scheme rules.",
            documents="Identity and eligibility documents as applicable",
            official_url="https://pmjay.gov.in/",
            status="Approved"
        ),

        Scheme(
            scheme_name="National Scholarship Portal",
            department="Ministry of Education",
            category="Education",
            government_type="Central",
            description="Portal for accessing participating government scholarship schemes.",
            benefits="Scholarship assistance according to the selected scheme.",
            documents="Income Certificate, Educational Certificate, Bank Details",
            official_url="https://scholarships.gov.in/",
            status="Approved"
        )

    ]

    for scheme in schemes:

        existing = Scheme.query.filter_by(
            scheme_name=scheme.scheme_name
        ).first()

        if not existing:
            db.session.add(scheme)

    db.session.commit()

    print("Sample schemes added successfully!")