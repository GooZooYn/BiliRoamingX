import java.io.*;
import java.nio.file.*;
import java.util.*;
import brut.androlib.smali.*;
import com.android.tools.smali.dexlib2.Opcodes;
import com.android.tools.smali.dexlib2.dexbacked.*;
import com.android.tools.smali.dexlib2.writer.builder.DexBuilder;
import com.android.tools.smali.dexlib2.writer.io.FileDataStore;
public class SmaliTool {
  public static void main(String[] args) throws Exception {
    if (args[0].equals("decode")) {
      File apk=new File(args[1]); String dexName=args[2]; File out=new File(args[3]);
      SmaliDecoder dec=new SmaliDecoder(apk,false);
      Object entryObj=dec.mDexContainer.getEntries().get(dexName); System.out.println("entry class="+(entryObj==null?"null":entryObj.getClass().getName()));
      DexBackedDexFile dex=(DexBackedDexFile)entryObj;
      if(dex==null) throw new RuntimeException("dex not found "+dexName+" entries="+dec.mDexContainer.getEntries().keySet());
      dec.decodeFile(dex,out); System.out.println("decoded "+dexName+" to "+out);
    } else if (args[0].equals("assemble")) {
      File dir=new File(args[1]); File out=new File(args[2]); int api=Integer.parseInt(args[3]);
      DexBuilder db=new DexBuilder(new Opcodes(api));
      SmaliBuilder sb=new SmaliBuilder(api);
      List<File> files=new ArrayList<>();
      Files.walk(dir.toPath()).filter(x->x.toString().endsWith(".smali")).forEach(x->files.add(x.toFile()));
      Collections.sort(files); System.out.println("smali files="+files.size());
      int n=0; for(File f:files){ if(!sb.buildFile(f,db)) throw new RuntimeException("failed "+f); n++; if(n%1000==0) System.out.println("parsed "+n); }
      db.writeTo(new FileDataStore(out)); System.out.println("wrote "+out+" bytes="+out.length()+" classes="+n);
    }
  }
}