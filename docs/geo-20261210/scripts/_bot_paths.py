import paramiko, re, collections
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("124.220.154.94", username="ubuntu",
          pkey=paramiko.RSAKey.from_private_key_file(r"C:\Users\李宜晋\.ssh\yxnr_leadgen"), timeout=25)
cmd = "sudo -n zcat -f /var/log/nginx/access.log* 2>/dev/null | tail -n 200000"
out = c.exec_command(cmd, timeout=300)[1].read().decode("utf-8", "ignore")
print("日志行数", len(out.splitlines()))
bots = ["bingbot","Googlebot","Baiduspider","GPTBot","OAI-SearchBot","Bytespider","YisouSpider","360Spider","PerplexityBot","ClaudeBot"]
per = {b: {"n":0,"paths":collections.Counter(),"code":collections.Counter()} for b in bots}
generic = collections.Counter()
for line in out.splitlines():
    for b in bots:
        if b in line:
            parts = line.split('"')
            req = parts[1].split() if len(parts) > 1 else ["",""]
            path = req[1] if len(req) > 1 else ""
            code = line.split('" ')[1][:3] if len(line.split('" ')) > 1 else "?"
            per[b]["n"] += 1
            seg = path.split("?")[0]
            key = "/local/" if seg.startswith("/local/") else ("/" if seg.count("/")<=1 else "/"+seg.strip("/").split("/")[0]+"/")
            per[b]["paths"][key] += 1
            per[b]["code"][code] += 1
            break
for b in bots:
    if per[b]["n"]:
        print(f"{b:14} {per[b]['n']:4} 状态 {dict(per[b]['code'])} 路径 {dict(per[b]['paths'].most_common(6))}")
c.close()
