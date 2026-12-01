package com.system.util;

import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.util.UUID;

public class FileUtil {
    
    public static String upload(MultipartFile file, String uploadPath) throws IOException {
        if (file.isEmpty()) {
            return null;
        }
        
        String originalFilename = file.getOriginalFilename();
        String suffix = originalFilename.substring(originalFilename.lastIndexOf("."));
        String filename = UUID.randomUUID().toString() + suffix;
        
        File dir = new File(uploadPath);
        if (!dir.exists()) {
            dir.mkdirs();
        }
        
        File dest = new File(uploadPath + filename);
        file.transferTo(dest);
        
        return filename;
    }
}

