package com.system.mapper;

import com.system.entity.Info;
import org.apache.ibatis.annotations.Param;
import java.util.List;

public interface InfoMapper {
    List<Info> findAll(@Param("categoryId") Long categoryId, 
                       @Param("tagId") Long tagId,
                       @Param("keyword") String keyword);
    
    List<Info> findFavoritesByUserId(@Param("userId") Long userId);
    
    Info findById(@Param("id") Long id);
    
    int insert(Info info);
    
    int update(Info info);
    
    int deleteById(@Param("id") Long id);
    
    int incrementViewCount(@Param("id") Long id);
    
    int countAll();
}

