from pathlib import Path
lessons=[]
for row in Path('lessons.txt').read_text().splitlines():
 if '|' not in row: group=row
 else: lessons.append((group,*row.split('|')))
links=[row.split('|') for row in Path('links.txt').read_text().splitlines()]
sheets=[
 ('chatgpt','ChatGPT essentials','Start a conversation and improve a first draft.',[2,1,5]),
 ('advanced','Advanced techniques','Work with evidence, handovers and human review.',[7,9,10]),
 ('comparison','AI tool comparison','Score two tools on the same task before you choose.',[3,45,50]),
 ('quick','Quick prompts','Three reusable prompts for creative work and research.',[27,31,39]),
 ('framework','Prompt frameworks','Use CLEAR, build a template and test the result.',[4,47,12]),
 ('agents','AI agents','Start with draft routing and plan for mistakes.',[13,46,18])]
