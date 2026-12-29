"""Normalize numbers in lowercased desktop commands without loading the UI."""

import re


def numeric_command(s):
 if not re.search(r'\b(volume|timer|remind)\b',s):return s
 words='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
 nums={w:i for i,w in enumerate(words)}
 nums.update({w:i*10 for i,w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split(),2)})
 def convert(m):
  parts=m[0].split()
  if parts==['one','hundred']:return '100'
  return str(sum(nums[x] for x in parts))
 return re.sub(r'\b(?:one hundred|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety) (?:'+'|'.join(words[1:10])+')|'+'|'.join(nums)+r')\b',convert,s)
