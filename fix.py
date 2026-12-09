p='shamy_taqsim/_segments.py'
s=open(p).read()
old='    if word == "":\n       return []\n    \n    forms = [word]'
new='    if word == "":\n        return []\n\n    forms = [word]'
assert old in s
open(p,'w').write(s.replace(old,new,1))
p2='tests/test_taqsim.py'
t=open(p2).read()
o2='        search_forms(None)\n\ndef test_search_forms_of_an_empty_string_is_empty():'
n2='        search_forms(None)\n\n\ndef test_search_forms_of_an_empty_string_is_empty():'
assert o2 in t
t=t.replace(o2,n2,1)
o3='    assert search_forms("", aggressive=True) == []\n# --- the package'
n3='    assert search_forms("", aggressive=True) == []\n\n\n# --- the package'
assert o3 in t
open(p2,'w').write(t.replace(o3,n3,1))
print('ok')
