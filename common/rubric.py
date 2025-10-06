
RUBRICS = {
  "Analyze":  {"Excellent":"Analizë e plotë e strukturuar", "Good":"Analizë e mirë me boshllëqe", "Needs Work":"Cekët/pa krahasime"},
  "Evaluate": {"Excellent":"Argumentim me evidenca të forta", "Good":"Argumentim i pranueshëm", "Needs Work":"Pa evidenca/kritere"},
  "Create":   {"Excellent":"Zgjidhje origjinale e funksionale", "Good":"Ide me kufizime", "Needs Work":"Jo koherente/jo funksionale"},
}

def rubric_report(outcomes):
    return {"Analyze": RUBRICS["Analyze"], "Evaluate": RUBRICS["Evaluate"], "Create": RUBRICS["Create"]}
