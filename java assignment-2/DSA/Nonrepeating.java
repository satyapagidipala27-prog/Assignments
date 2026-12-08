import java.util.*;
class Nonrepeating
{
    public static void main(String[] args){
        Scanner sc=new Scanner(System.in);
        String str=sc.next();
        char[] arr=str.toCharArray();
        int n=arr.length;
        for(int i=0;i<n;i++) {
            int count=0;
            for(int j=0;j<n;j++){
                if(i!=j && arr[i]==arr[j]){
                    count++;
                    break;
                }


                }
            if(count==0){
                System.out.print(arr[i]);
                break;

            }



            }


        }



}
