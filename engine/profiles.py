"""Generate stack-aware recommendations, not fabricated tests or release evidence."""
from pathlib import Path
from .core import *

def build_profile(repo,kind):
    repo=Path(repo).resolve();require(kind in {'website','social','general'},'unknown project kind')
    package=read_json(repo/'package.json') if (repo/'package.json').exists() else {}
    deps={**package.get('dependencies',{}),**package.get('devDependencies',{})}
    scripts=package.get('scripts',{})
    lockfiles=[p.name for p in repo.iterdir() if p.is_file() and p.name in {'package-lock.json','pnpm-lock.yaml','yarn.lock','bun.lock','bun.lockb'}]
    manager='pnpm' if 'pnpm-lock.yaml' in lockfiles else 'yarn' if 'yarn.lock' in lockfiles else 'bun' if any(x.startswith('bun.') for x in lockfiles) else 'npm'
    framework=[k for k in ['astro','next','react','vue','svelte','@sveltejs/kit'] if k in deps]
    skills=['systematic-debugging','verification-before-completion']
    if 'react' in deps:skills+=['vercel-react-best-practices','vercel-composition-patterns']
    if kind=='website':skills+=['webapp-testing','web-quality-audit']
    if kind=='social':skills+=['social','image','social-visual-production','zh-hk-copy-craft']
    commands=[{'id':k,'argv':[manager,'run',k],'status':'DISCOVERED_NOT_RUN'} for k in ['lint','typecheck','test','build'] if k in scripts]
    needed={'website':['functional','responsive','accessibility','performance','claims','rights'],
      'social':['exact_dimensions','nested_text','inventory','claims','rights','human_thumbnail_review'],
      'general':['behaviour_tests','security_by_risk','human_scope_review']}[kind]
    result={'schema':1,'kind':kind,'frameworks':framework,'package_manager':manager,'lockfiles':lockfiles,'recommended_skills':skills,'discovered_commands':commands,
       'quality_lanes':{k:'REQUIRED_NOT_RUN' for k in needed},'auto_executes':False,
       'note':'Identify API/database/auth/deployment risks at kickoff. A profile is a requirement, not evidence of a passing test.'}
    target=repo/'.ai/PROJECT-PROFILE.json';require(not target.exists(),'profile exists; review an explicit update instead of overwriting')
    write_json(target,result);return result
