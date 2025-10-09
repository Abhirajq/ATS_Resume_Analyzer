def get_course_suggestions(missing_keywords: set, max_suggestions=5):
    """
    Analyzes missing keywords and returns relevant course suggestions.
    Simulates API lookup by mapping common missing skills to popular course titles.
    """
    if not missing_keywords:
        return []

    # Simplified skill-to-course mapping for demonstration
    course_map = {
        "python": "Python for Everybody (University of Michigan)",
        "sql": "SQL for Data Science (UC Davis)",
        "data analysis": "Google Data Analytics Professional Certificate",
        "aws": "AWS Fundamentals: Migrating to the Cloud (AWS)",
        "machine learning": "Machine Learning Specialization (Stanford University)",
        "javascript": "Front-End Web Development with React (The Hong Kong University)",
        "leadership": "Introduction to Project Management (UCI)",
        "nlp": "Natural Language Processing Specialization (DeepLearning.AI)",
        "c++": "C++ for C Programmers (UC Santa Cruz)",
    }
    
    suggestions = []
    
    # Prioritize suggestions based on hardcoded mapping
    for keyword in missing_keywords:
        if keyword in course_map:
            suggestions.append(f"*{keyword.capitalize()}*: {course_map[keyword]}")
            if len(suggestions) >= max_suggestions:
                break
    
    if not suggestions and missing_keywords:
        # Generic suggestion if specific mapping isn't found
        suggestions.append(f"Explore topics related to {', '.join(list(missing_keywords)[:2])} on Coursera.")

    return suggestions