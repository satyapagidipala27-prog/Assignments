import java.util.ArrayList;
import java.util.Scanner;
import java.util.*;

class rotation
{
    public static void main(String[] args)
    {

        Scanner sc=new Scanner(System.in);

        ArrayList<Integer> a=new ArrayList<>();
        int n=sc.nextInt();

        for(int i=0;i<n;i++)
        {
            a.add(sc.nextInt());
            System.out.print(a.get(i));
        }

        int d=sc.nextInt();
        d=d%n;
        ArrayList<Integer> b=new ArrayList<>();


        for(int i=d+1;i<=n-1;i++){
            b.add(a.get(i));
        }
        for(int i=0;i<=n-d-1;i++)
        {
            b.add(a.get(i));

        }

        for(int i=0;i<n;i++)
        {
            System.out.print(b.get(i));



        }



    }
}
