package mod;
import javax.microedition.rms.RecordStore;
import x.x7cd;
public final class BoMong { public static void note(String t){BuffScr.note(t);}
 public static final int PET_PRICE=400;
 public static final int SKIP_PRICE=200;
 public static final int MAX_SKIP=5;
 private static final String STORE="dauthanbomong";
 private BoMong(){}
 private static x7cd player(Object o){ return o instanceof x7cd ? (x7cd)o : null; }
 public static boolean canBuyPet(Object o){
  x7cd p=player(o); return p!=null && !p.x5p9_Z && p.x4qd_I>=PET_PRICE;
 }
 public static void noteBuyPetBlocked(Object o){
  x7cd p=player(o);
  if(p==null) BuffScr.note("Chưa có nhân vật.");
  else if(p.x5p9_Z) BuffScr.note("Bạn đã có đệ tử rồi.");
  else BuffScr.note("Cần 400 ngọc để nhận đệ tử.");
 }
 public static boolean chargePet(Object o){
  x7cd p=player(o);
  if(!canBuyPet(p)){ noteBuyPetBlocked(p); return false; }
  p.x4qd_I-=PET_PRICE; return true;
 }
 private static boolean questDone(x7cd p){ return p.xi3g_I>=Quest.LAST; }
 private static String key(x7cd p){
  String n=p.x3u4_String==null?"":p.x3u4_String; StringBuffer b=new StringBuffer();
  for(int i=0;i<n.length();i++){ String h=Integer.toHexString(n.charAt(i)); while(h.length()<4)h="0"+h; b.append(h); }
  return b.toString()+"_"+p.x3u4_B;
 }
 private static int readCount(String k){
  RecordStore rs=null;
  try{ rs=RecordStore.openRecordStore(STORE,true);
   for(int i=1;i<=rs.getNumRecords();i++){ byte[] d=rs.getRecord(i); if(d==null)continue; String s=new String(d,"UTF-8"); int c=s.lastIndexOf(':'); if(c>0 && s.substring(0,c).equals(k)) return Integer.parseInt(s.substring(c+1)); }
  }catch(Exception e){} finally{ if(rs!=null)try{rs.closeRecordStore();}catch(Exception e){} }
  return 0;
 }
 private static void writeCount(String k,int v){
  RecordStore rs=null;
  try{ rs=RecordStore.openRecordStore(STORE,true); byte[] d=(k+":"+v).getBytes("UTF-8");
   for(int i=1;i<=rs.getNumRecords();i++){ byte[] old=rs.getRecord(i); if(old==null)continue; String s=new String(old,"UTF-8"); int c=s.lastIndexOf(':'); if(c>0 && s.substring(0,c).equals(k)){ rs.setRecord(i,d,0,d.length); return; } }
   rs.addRecord(d,0,d.length);
  }catch(Exception e){} finally{ if(rs!=null)try{rs.closeRecordStore();}catch(Exception e){} }
 }
 public static int skipUsed(Object o){ x7cd p=player(o); return p==null?MAX_SKIP:readCount(key(p)); }
 public static boolean skipQuest(Object o){
  x7cd p=player(o);
  if(p==null){ BuffScr.note("Chưa có nhân vật."); return false; }
  if(questDone(p)){ BuffScr.note("Bạn đã xong nhiệm vụ chính."); return false; }
  String k=key(p); int used=readCount(k);
  if(used>=MAX_SKIP){ BuffScr.note("Đã bỏ qua đủ 5 bước nhiệm vụ."); return false; }
  if(p.x4qd_I<SKIP_PRICE){ BuffScr.note("Cần 200 ngọc để bỏ qua bước nhiệm vụ."); return false; }
  p.x4qd_I-=SKIP_PRICE; writeCount(k,used+1); Quest.done();
  BuffScr.note("Đã bỏ qua 1 bước nhiệm vụ ("+(used+1)+"/5)."); return true;
 }
}
