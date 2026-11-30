def check_eligibility(profile, scheme):

    reasons = []
    missing_information = []

    # Check minimum age
    if scheme.min_age is not None:
        if profile.age is None:
            missing_information.append("Age information missing")
        elif profile.age < scheme.min_age:
            reasons.append(f"Minimum age required: {scheme.min_age}")

    # Check maximum age
    if scheme.max_age is not None:
        if profile.age is None:
            missing_information.append("Age information missing")
        elif profile.age > scheme.max_age:
            reasons.append(f"Maximum age allowed: {scheme.max_age}")

    # Check annual income
    if scheme.max_income is not None:
        if profile.annual_income is None:
            missing_information.append("Income information missing")
        elif profile.annual_income > scheme.max_income:
            reasons.append(
                f"Maximum annual income allowed: ₹{scheme.max_income}"
            )

    # Check occupation
    if scheme.occupation:
        if not profile.occupation:
            missing_information.append("Occupation information missing")
        elif profile.occupation.lower() != scheme.occupation.lower():
            reasons.append(f"Occupation must be {scheme.occupation}")

    # Check education
    if scheme.education:
        if not profile.education:
            missing_information.append("Education information missing")
        elif profile.education.lower() != scheme.education.lower():
            reasons.append(f"Education requirement: {scheme.education}")

    # Check social category
    if scheme.category_requirement:
        if not profile.social_category:
            missing_information.append("Social category information missing")
        elif profile.social_category.lower() != scheme.category_requirement.lower():
            reasons.append(
                f"Category requirement: {scheme.category_requirement}"
            )

    # Check state
    if scheme.state:
        if not profile.state:
            missing_information.append("State information missing")
        elif profile.state.lower() != scheme.state.lower():
            reasons.append(f"Scheme is restricted to {scheme.state}")

    # Determine final result
    if reasons:
        status = "Not Eligible"
    elif missing_information:
        status = "Needs Verification"
    else:
        status = "Potentially Eligible"

    return {
        "status": status,
        "reasons": reasons,
        "missing_information": missing_information
    }